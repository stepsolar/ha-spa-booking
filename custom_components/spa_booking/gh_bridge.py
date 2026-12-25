"""WhatsApp through Gestione Hotel (3.25.0).

When the hotel already links its WhatsApp number in Gestione Hotel, Spa Booking
can use that same number instead of linking one of its own: confirmations,
reminders and replies go out through Gestione Hotel, and the guests' answers
come back to Spa Booking (and stay visible in Gestione Hotel's chat too).

The connection is a key created in Gestione Hotel › Comunicazioni › Collega
WhatsApp, and Gestione Hotel's address. Spa Booking only ever calls Gestione
Hotel; Gestione Hotel never has to reach Spa Booking:

* sends go to ``POST /api/spa/whatsapp/send/{text,image,document}``;
* the messages and reactions that arrive are read with a long wait on
  ``GET /api/spa/whatsapp/events?after=…&wait=25``. They come in WAHA's shape,
  so they go to the same handler as the built-in connection's events;
* received photos come from ``/api/spa/whatsapp/media``, LIDs are resolved by
  ``/api/spa/whatsapp/lid``.

This class offers the same methods as ``WaBridge``, so every sender of the
integration works unchanged. Linking and unlinking the number happen in
Gestione Hotel: here they are refused with a clear message.
"""

from __future__ import annotations

import asyncio
import base64
import contextlib
import logging
from typing import TYPE_CHECKING, Any

from aiohttp import ClientError, ClientSession, ClientTimeout
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .waha import WahaAuthenticationError, WahaConnectionError, WahaError, WahaServer

if TYPE_CHECKING:
    from .waha_inbound import WahaInbound

_LOGGER = logging.getLogger(__name__)

#: Session name the events carry when they reach the inbound handler.
SESSION = "spa"
#: Seconds Gestione Hotel keeps a request open waiting for a new message.
WAIT = 25
CALL_TIMEOUT = ClientTimeout(total=75)
POLL_TIMEOUT = ClientTimeout(total=WAIT + 20)
#: Pause after a failed read, growing up to the last value.
RETRY_DELAYS = (2, 5, 15, 30, 60)
STATE_LABELS = {
    "missing": "Gestione Hotel non raggiungibile",
    "stopped": "Fermo",
    "starting": "Avvio in corso",
    "not_linked": "Numero non collegato in Gestione Hotel",
    "pairing": "In attesa del collegamento in Gestione Hotel",
    "connected": "Connesso tramite Gestione Hotel",
    "disconnected": "Collegamento interrotto in Gestione Hotel",
    "unauthorized": "Chiave di Gestione Hotel non valida",
}
LINK_IN_GH = "Il numero si collega e si scollega in Gestione Hotel › Comunicazioni › Collega WhatsApp."


class GhBridge:
    """Send and receive WhatsApp through Gestione Hotel."""

    def __init__(self, hass: HomeAssistant, inbound: WahaInbound, url: str, key: str) -> None:
        self._hass = hass
        self._inbound = inbound
        self.url = (url or "").strip().rstrip("/")
        self.key = (key or "").strip()
        self.listeners: list[Any] = []
        self.state = "stopped"
        self.detail = ""
        self._task: asyncio.Task | None = None
        self._stopping = False
        self._after: int | None = None

    # ------------------------------------------------------------- lifecycle

    @property
    def running(self) -> bool:
        return self._task is not None and not self._task.done()

    @property
    def _session(self) -> ClientSession:
        return async_get_clientsession(self._hass)

    async def async_start(self) -> None:
        if self.running:
            return
        self._stopping = False
        if not self.url or not self.key:
            self._set_state("missing", "Scrivi l'indirizzo di Gestione Hotel e la chiave.")
            return
        self._set_state("starting", "")
        self._task = self._hass.async_create_background_task(self._async_follow(), "spa_booking_gh_whatsapp")

    async def async_stop(self) -> None:
        self._stopping = True
        task, self._task = self._task, None
        if task is not None:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await task
        self._set_state("stopped", "")

    async def _async_follow(self) -> None:
        """Read the messages that arrive, for as long as the connection is on."""
        failures = 0
        while not self._stopping:
            try:
                if self._after is None:
                    first = await self._get("/events", params={"after": -1})
                    self._after = int(first.get("last") or 0)
                    await self._async_refresh_state()
                data = await self._get("/events", params={"after": self._after, "wait": WAIT}, limit=POLL_TIMEOUT)
                failures = 0
                for event in data.get("events") or []:
                    await self._async_dispatch(event)
                self._after = int(data.get("last") or self._after)
                if self.state != "connected":
                    await self._async_refresh_state()
            except asyncio.CancelledError:
                raise
            except WahaAuthenticationError as err:
                self._set_state("unauthorized", str(err))
                await asyncio.sleep(RETRY_DELAYS[-1])
            except WahaError as err:
                self._set_state("missing", str(err))
                await asyncio.sleep(RETRY_DELAYS[min(failures, len(RETRY_DELAYS) - 1)])
                failures += 1

    async def _async_dispatch(self, event: dict[str, Any]) -> None:
        if not isinstance(event, dict) or event.get("event") not in ("message", "message.reaction"):
            return
        event = {**event, "session": SESSION}
        try:
            await self._inbound.async_handle_event(event)
        except Exception:
            _LOGGER.exception("Messaggio WhatsApp da Gestione Hotel non gestito")

    async def _async_refresh_state(self) -> None:
        with contextlib.suppress(WahaError):
            status = await self._get("/status")
            self._set_state(str(status.get("state") or "missing"), str(status.get("detail") or ""), status)

    def _set_state(self, state: str, detail: str, info: dict[str, Any] | None = None) -> None:
        self._info = info or getattr(self, "_info", {})
        if (state, detail) == (self.state, self.detail):
            return
        previous = self.state
        self.state, self.detail = state, detail
        if state in ("unauthorized", "disconnected") or (previous == "connected" and state != "connected"):
            _LOGGER.warning("WhatsApp tramite Gestione Hotel: %s %s", STATE_LABELS.get(state, state), detail)
        for listener in list(self.listeners):
            listener()

    # ------------------------------------------------------------------ API

    @property
    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.key}"}

    async def _request(self, method: str, path: str, *, limit: ClientTimeout = CALL_TIMEOUT, **kwargs: Any) -> dict[str, Any]:
        if not self.url or not self.key:
            raise WahaConnectionError("Gestione Hotel non configurato: indirizzo e chiave in Configurazione › WhatsApp")
        try:
            async with self._session.request(
                method, f"{self.url}/api/spa/whatsapp{path}", headers=self._headers, timeout=limit, **kwargs
            ) as response:
                if response.status == 401:
                    raise WahaAuthenticationError("Gestione Hotel ha rifiutato la chiave: creane una nuova e incollala qui")
                if response.status >= 400:
                    raise WahaError(f"Gestione Hotel ha risposto {response.status}")
                data = await response.json(content_type=None)
        except (ClientError, TimeoutError, ValueError) as err:
            raise WahaConnectionError(f"Gestione Hotel non raggiungibile su {self.url}: {err}") from err
        return data if isinstance(data, dict) else {}

    async def _get(self, path: str, **kwargs: Any) -> dict[str, Any]:
        return await self._request("GET", path, **kwargs)

    async def async_status(self) -> dict[str, Any]:
        """State and linked number, for the card."""
        try:
            status = await self._get("/status")
        except WahaAuthenticationError as err:
            return {"state": "unauthorized", "label": STATE_LABELS["unauthorized"], "detail": str(err), "via": "gestione_hotel"}
        except WahaError as err:
            return {"state": "missing", "label": STATE_LABELS["missing"], "detail": str(err), "via": "gestione_hotel"}
        state = str(status.get("state") or "missing")
        status["state"] = state
        status["label"] = STATE_LABELS.get(state, status.get("label") or state)
        status["via"] = "gestione_hotel"
        status.pop("qr", None)
        return status

    async def async_pair_start(self) -> dict[str, Any]:
        raise WahaError(LINK_IN_GH)

    async def async_pair_code(self, phone: str) -> str:
        raise WahaError(LINK_IN_GH)

    async def async_logout(self) -> None:
        raise WahaError(LINK_IN_GH)

    # ----------------------------------------- the WahaClient interface

    async def async_send_text(self, chat_id: str, text: str, *, link_preview: bool = True) -> dict[str, Any]:
        """Send one text message; a refused destination is reported, not raised."""
        if not chat_id:
            return {"sent": False, "error": "nessun destinatario"}
        result = await self._request("POST", "/send/text", json={"chat_id": chat_id, "text": text})
        return {"sent": bool(result.get("sent")), "message_id": result.get("message_id"),
                "error": str(result.get("error") or "")}

    async def async_send_image(
        self, chat_id: str, image: str | bytes, *, caption: str = "", filename: str = "immagine.jpg",
        mimetype: str = "image/jpeg",
    ) -> dict[str, Any]:
        """Send one picture, from bytes or from a URL fetched here."""
        if not chat_id:
            return {"sent": False, "error": "nessun destinatario"}
        if not isinstance(image, bytes):
            try:
                async with self._session.get(str(image), timeout=ClientTimeout(total=30)) as response:
                    response.raise_for_status()
                    image = await response.read()
                    mimetype = response.content_type or mimetype
            except (ClientError, TimeoutError) as err:
                return {"sent": False, "error": f"immagine non scaricabile: {err}"}
        return await self._request("POST", "/send/image", json={
            "chat_id": chat_id, "image": base64.b64encode(image).decode("ascii"), "mimetype": mimetype,
            "filename": filename, "caption": caption})

    async def async_send_file(
        self, chat_id: str, data: bytes, *, mimetype: str, filename: str, caption: str = ""
    ) -> dict[str, Any]:
        """A photo (as a picture) or any other file (as a document)."""
        if mimetype.startswith("image/") and mimetype != "image/svg+xml":
            return await self.async_send_image(chat_id, data, caption=caption, filename=filename, mimetype=mimetype)
        if not chat_id:
            return {"sent": False, "error": "nessun destinatario"}
        return await self._request("POST", "/send/document", json={
            "chat_id": chat_id, "data": base64.b64encode(data).decode("ascii"), "mimetype": mimetype,
            "filename": filename, "caption": caption})

    async def async_send_voice(self, chat_id: str, data: bytes, seconds: int = 0,
                               waveform: bytes = b"") -> dict[str, Any]:
        """A voice message (3.32.0); an older Gestione Hotel gets it as a file.

        3.32.2: with its length and bars (seconds, waveform in base64).
        """
        if not chat_id:
            return {"sent": False, "error": "nessun destinatario"}
        try:
            return await self._request("POST", "/send/voice", json={
                "chat_id": chat_id, "data": base64.b64encode(data).decode("ascii"),
                "seconds": int(seconds or 0), "waveform": base64.b64encode(waveform).decode("ascii")})
        except WahaError as err:
            if "404" not in str(err):
                raise
        return await self.async_send_file(chat_id, data, mimetype="audio/ogg", filename="vocale.ogg")

    async def async_fetch_media(self, media: dict[str, Any]) -> tuple[bytes, str] | None:
        """The bytes of a received photo or file, through Gestione Hotel."""
        url = str(media.get("url") or "")
        if not url or not self.url:
            return None
        try:
            async with self._session.get(
                f"{self.url}/api/spa/whatsapp/media", params={"url": url}, headers=self._headers, timeout=CALL_TIMEOUT
            ) as response:
                if response.status != 200:
                    return None
                return await response.read(), response.content_type or str(media.get("mimetype") or "")
        except (ClientError, TimeoutError):
            return None

    async def async_delete_message(self, chat_id: str, message_id: str) -> dict[str, Any]:
        """Delete a sent message for everyone (3.29.0), through Gestione Hotel."""
        if not chat_id or not message_id:
            return {"deleted": False, "error": "messaggio sconosciuto"}
        try:
            result = await self._request("POST", "/delete", json={"chat_id": chat_id, "message_id": message_id})
        except WahaError as err:
            if "404" in str(err):
                return {"deleted": False, "error": "aggiorna Gestione Hotel per poter eliminare i messaggi"}
            raise
        return {"deleted": bool(result.get("deleted")), "error": str(result.get("error") or "")}

    async def async_resolve_lid(self, lid: str) -> str | None:
        result = await self._get("/lid", params={"lid": lid})
        value = result.get("chat_id")
        return str(value) if value else None

    async def async_get_server(self) -> WahaServer:
        """Version and engine, for the card's connection test."""
        status = await self._get("/status")
        if status.get("state") != "connected":
            raise WahaConnectionError(f"WhatsApp di Gestione Hotel: {status.get('label') or status.get('state')}")
        return WahaServer(version=str(status.get("version") or ""), engine="Gestione Hotel")

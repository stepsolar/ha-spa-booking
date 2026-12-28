"""Two Spa Booking kept in step (3.27.0): Impostazioni › Collegamento.

Two installations on different servers — Home Assistant and the Spa Booking
of Gestione Hotel, or any two — work as one: every booking, change,
cancellation, client, voucher, closure, the price list and the shared
settings made on one side reach the other.

How it works:

* every record (and every shared setting) is tracked by a hash; a save that
  changes it gives it the next local number (``seq``) and the time;
* one side, the one with the other's address and key, calls the other every
  few seconds and right after a save: it sends what changed here since the
  last call and gets back what changed there. Only one side needs to reach
  the other;
* what arrives is applied as it is and never sent back; when both sides
  changed the same record, the latest change wins;
* two bookings of the same operator in the same hour, one from each side,
  are both kept and marked as a conflict for the desk to solve;
* a server that was off catches up at the next call: nothing is lost.

Only the side chosen in the link sends the automatic messages (reminders,
review requests, the operators' day…), so a guest never gets them twice.
What stays local: users and their menus, keys and passwords, the WhatsApp,
email, Google, Telegram and shop connections, and the website form's key.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import timedelta
import hashlib
import hmac
import json
import logging
import secrets
from typing import TYPE_CHECKING, Any
import uuid

from aiohttp import ClientError, ClientTimeout, web

from homeassistant.components.http import KEY_HASS, HomeAssistantView
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    DOMAIN,
    KEY_APPOINTMENTS,
    KEY_CATEGORIES,
    KEY_CLIENTS,
    KEY_CLOSURES,
    KEY_OPERATORS,
    KEY_PARTNERS,
    KEY_PROMO_VOUCHERS,
    KEY_REQUESTS,
    KEY_SETTINGS,
    KEY_SITE_CONTACTS,
    KEY_SLOT_BLOCKS,
    KEY_TREATMENTS,
    KEY_VOUCHERS,
    KEY_SUBSCRIPTIONS,
    KEY_AGENCIES,
)
from .exceptions import ValidationError
from .normalize import (
    _norm_appointment,
    _norm_category,
    _norm_client,
    _norm_closure,
    _norm_operator,
    _norm_partner,
    _norm_promo_voucher,
    _norm_subscription,
    _norm_agency,
    _norm_request,
    _norm_slot_block,
    _norm_treatment,
    _norm_voucher,
    occupies_slot,
)
from .site_contacts import norm_contact

if TYPE_CHECKING:
    from .coordinator import SpaBookingCoordinator

_LOGGER = logging.getLogger(__name__)

SYNC_URL = "/api/spa_booking/sync"
STORE_KEY = "spa_booking.sync"
#: How often the connecting side calls the other, and how soon after a save.
POLL_SECONDS = 15
PUSH_DELAY = 2
#: Changes per call: a first link of thousands of records takes a few calls.
BATCH = 300
#: Calls in one round, so a very long backlog cannot keep the loop busy.
MAX_ROUNDS = 40
TIMEOUT = ClientTimeout(total=60)

#: The lists kept in step, with the function that gives each record its shape.
COLLECTIONS: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
    KEY_CATEGORIES: _norm_category,
    KEY_TREATMENTS: _norm_treatment,
    KEY_OPERATORS: _norm_operator,
    KEY_CLIENTS: _norm_client,
    KEY_APPOINTMENTS: _norm_appointment,
    KEY_REQUESTS: _norm_request,
    KEY_SLOT_BLOCKS: _norm_slot_block,
    KEY_CLOSURES: _norm_closure,
    KEY_VOUCHERS: _norm_voucher,
    KEY_PROMO_VOUCHERS: _norm_promo_voucher,
    KEY_PARTNERS: _norm_partner,
    KEY_SUBSCRIPTIONS: _norm_subscription,
    KEY_AGENCIES: _norm_agency,
    KEY_SITE_CONTACTS: norm_contact,
}
SETTINGS = "settings"
#: What makes an appointment take a slot: a change here is checked for a clash.
_SLOT_FIELDS = ("start", "end", "operator_id", "status")

#: Settings that belong to one installation: who uses it, its keys and the
#: connections it holds (WhatsApp, email, Google, Telegram, the shop).
LOCAL_SETTINGS = frozenset({
    "permissions", "profiles", "menu_access",
    "ai_enabled", "ai_key_hash", "ai_key_hint", "ai_key_created", "ai_permissions",
    "whatsapp_engine", "web_token", "web_public_url", "web_enabled",
    "camera_entities", "spa_entities", "card_js_version", "scheduler_enabled",
    "site_last_error", "site_last_result", "site_last_sync",
})
LOCAL_PREFIXES = ("sync_", "gh_", "google_", "gdrive_", "smtp_", "email_", "wp_", "telegram_")


def shared_setting(key: str) -> bool:
    """Whether a setting is the same on both sides."""
    return key not in LOCAL_SETTINGS and not key.startswith(LOCAL_PREFIXES)


def digest(value: Any) -> str:
    """A short fingerprint of a record: equal records, equal fingerprints."""
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha1(raw.encode()).hexdigest()[:16]


def new_key() -> tuple[str, str]:
    """A fresh link key and the hash that is kept (the key never is)."""
    key = "sbsync_" + secrets.token_urlsafe(32)
    return key, hashlib.sha256(key.encode()).hexdigest()


def _version_tuple(text: str) -> tuple[int, ...]:
    out = []
    for part in str(text or "").split(".")[:3]:
        digits = "".join(ch for ch in part if ch.isdigit())
        out.append(int(digits) if digits else 0)
    return tuple(out)


def _my_version() -> str:
    from .coordinator import INTEGRATION_VERSION

    return str(INTEGRATION_VERSION or "")


def _empty_state() -> dict[str, Any]:
    return {
        "instance": uuid.uuid4().hex,
        # This side's key, for the other to connect here.
        "key_hash": "", "key_hint": "", "key_created": "",
        # The other's address and key, when this side connects.
        "peer_url": "", "peer_key": "",
        "peer_instance": "",
        # The other's Spa Booking version (3.30.0; empty: older than that).
        "peer_version": "",
        # Which installation sends the automatic messages, and since when.
        "sender": {"who": "", "at": ""},
        # Local numbering, and what was exchanged.
        "seq": 0, "recv_seq": 0, "sent_ack": 0,
        "items": {},
        "indexed": False,
        "last_ok": "", "last_error": "", "last_try": "",
        "last_in": 0, "last_out": 0,
    }


def _after(now: str, entry: list[Any] | None) -> str:
    """The time of a change: never before the version it changed.

    A change made after the other side's version was received always wins,
    even when the two clocks are a little apart.
    """
    if entry is None or not entry[1] or entry[1] < now:
        return now
    previous = dt_util.parse_datetime(str(entry[1]))
    if previous is None:
        return now
    return (previous + timedelta(microseconds=1)).isoformat()


def _k(collection: str, item_id: str) -> str:
    return f"{collection}\t{item_id}"


class SyncEngine:
    """The link of one installation with another."""

    def __init__(self, hass: Any, coordinator: SpaBookingCoordinator, store: Any = None) -> None:
        self.hass = hass
        self.coordinator = coordinator
        self._store = store if store is not None else Store(hass, 1, STORE_KEY)
        self.state: dict[str, Any] = _empty_state()
        self._unsub: Callable[[], None] | None = None
        self._push: Callable[[], None] | None = None
        self._running = asyncio.Lock()
        #: Set while records from the other side are written, so that save
        #: does not schedule a call back for what just came in.
        self._applying = False

    # ------------------------------------------------------------ state

    async def async_load(self) -> None:
        stored = await self._store.async_load()
        if isinstance(stored, dict):
            state = _empty_state()
            state.update(stored)
            self.state = state
        if self.active and not self.state.get("indexed"):
            self.note_local()

    def _save_state(self) -> None:
        self._store.async_delay_save(lambda: self.state, 1)

    @property
    def instance(self) -> str:
        return str(self.state.get("instance") or "")

    @property
    def connects(self) -> bool:
        """This side calls the other (it holds the other's address and key)."""
        return bool(self.state.get("peer_url") and self.state.get("peer_key"))

    @property
    def listens(self) -> bool:
        """The other may call here (this side created a key)."""
        return bool(self.state.get("key_hash"))

    @property
    def active(self) -> bool:
        return self.connects or self.listens

    def is_sender(self) -> bool:
        """Whether this installation sends the automatic messages.

        Alone it always does. Linked, only the side chosen in the link; with
        no choice yet, the side the other connects to (the one that was there
        first and created the key).
        """
        if not self.active:
            return True
        who = str((self.state.get("sender") or {}).get("who") or "")
        if who:
            return who == self.instance
        return not self.connects

    def peer_at_least(self, version: str) -> bool:
        """Whether the linked Spa Booking runs ``version`` or later."""
        return _version_tuple(str(self.state.get("peer_version") or "")) >= _version_tuple(version)

    def key_ok(self, provided: str) -> bool:
        stored = str(self.state.get("key_hash") or "")
        if not stored or not provided:
            return False
        return hmac.compare_digest(stored, hashlib.sha256(provided.encode()).hexdigest())

    # ------------------------------------------------------- local index

    def _records(self) -> dict[str, Any]:
        """Every record kept in step, by key, as it is now."""
        data = self.coordinator._data
        out: dict[str, Any] = {}
        for collection in COLLECTIONS:
            for item in data.get(collection) or []:
                item_id = str(item.get("id") or "")
                if item_id:
                    out[_k(collection, item_id)] = item
        for key, value in (data.get(KEY_SETTINGS) or {}).items():
            if shared_setting(key):
                out[_k(SETTINGS, key)] = value
        return out

    def note_local(self) -> int:
        """Number what changed here since the last save; return how many.

        Called by every save: a record whose fingerprint moved is a change of
        this side, and a record gone is a deletion.
        """
        if not self.active:
            return 0
        items: dict[str, list[Any]] = self.state["items"]
        now = dt_util.utcnow().isoformat()
        current = self._records()
        changed = 0
        for key, value in current.items():
            fingerprint = digest(value)
            entry = items.get(key)
            if entry is None or entry[0] != fingerprint:
                self.state["seq"] += 1
                items[key] = [fingerprint, _after(now, entry), self.state["seq"], "l"]
                changed += 1
        for key, entry in items.items():
            if key not in current and entry[0] is not None:
                self.state["seq"] += 1
                items[key] = [None, _after(now, entry), self.state["seq"], "l"]
                changed += 1
        if not self.state.get("indexed"):
            self.state["indexed"] = True
            changed = changed or 1
        if changed:
            self._save_state()
            if self.connects and not self._applying:
                self._schedule_push()
        return changed

    def pending(self) -> int:
        """Changes of this side the other has not confirmed yet."""
        ack = int(self.state.get("sent_ack") or 0)
        return sum(1 for e in self.state["items"].values() if e[3] == "l" and e[2] > ack)

    def changes_since(self, since: int, limit: int = BATCH) -> tuple[list[dict[str, Any]], int, bool]:
        """This side's changes after ``since``: the list, the last number, more?"""
        entries = sorted(
            ((key, e) for key, e in self.state["items"].items() if e[3] == "l" and e[2] > since),
            key=lambda pair: pair[1][2],
        )
        more = len(entries) > limit
        entries = entries[:limit]
        current = self._records() if entries else {}
        out = []
        for key, entry in entries:
            collection, item_id = key.split("\t", 1)
            value = current.get(key) if entry[0] is not None else None
            out.append({"c": collection, "id": item_id, "ts": entry[1], "seq": entry[2],
                        "v": value, "del": entry[0] is None or value is None})
        upto = entries[-1][1][2] if entries else max(since, int(self.state["seq"]))
        if not more:
            upto = max(upto, int(self.state["seq"]))
        return out, upto, more

    def snapshot(self) -> list[dict[str, Any]]:
        """Everything kept in step, as a list of changes."""
        items = self.state["items"]
        out = []
        for key, value in self._records().items():
            collection, item_id = key.split("\t", 1)
            entry = items.get(key) or [None, dt_util.utcnow().isoformat(), 0, "l"]
            out.append({"c": collection, "id": item_id, "ts": entry[1], "seq": entry[2], "v": value, "del": False})
        return out

    # ------------------------------------------------------------ apply

    def _peer_newer(self, entry: list[Any] | None, ts: str) -> bool:
        """Whether the other's change beats ours (the latest one wins)."""
        if entry is None or entry[3] != "l":
            return True
        if ts != entry[1]:
            return ts > entry[1]
        # Same instant: the same answer on both sides, by the instance names.
        return str(self.state.get("peer_instance") or "") > self.instance

    def apply(self, changes: list[dict[str, Any]]) -> list[str]:
        """Write the other's changes here; return the appointments written.

        The caller holds the data lock and saves afterwards.
        """
        data = self.coordinator._data
        items: dict[str, list[Any]] = self.state["items"]
        settings = data.get(KEY_SETTINGS) or {}
        snap = getattr(self.coordinator, "_history_snap", None)
        written: list[str] = []
        positions: dict[str, dict[str, int]] = {}
        for change in changes:
            collection = str(change.get("c") or "")
            item_id = str(change.get("id") or "")
            ts = str(change.get("ts") or "")
            if not item_id or (collection not in COLLECTIONS and collection != SETTINGS):
                continue
            key = _k(collection, item_id)
            if not self._peer_newer(items.get(key), ts):
                continue
            deleted = bool(change.get("del"))
            value = change.get("v")
            if collection == SETTINGS:
                if not shared_setting(item_id):
                    continue
                if not deleted:
                    settings[item_id] = value
                fingerprint = None if deleted else digest(settings.get(item_id))
                items[key] = [fingerprint, ts, (items.get(key) or [0, 0, 0])[2], "r"]
                continue
            if not deleted and not isinstance(value, dict):
                continue
            records = data.setdefault(collection, [])
            if collection not in positions:
                positions[collection] = {str(r.get("id")): i for i, r in enumerate(records)}
            index = positions[collection]
            if deleted:
                if item_id in index:
                    records.pop(index[item_id])
                    positions[collection] = {str(r.get("id")): i for i, r in enumerate(records)}
                if collection == KEY_APPOINTMENTS and isinstance(snap, dict):
                    snap.pop(item_id, None)
                items[key] = [None, ts, (items.get(key) or [0, 0, 0])[2], "r"]
                continue
            record = COLLECTIONS[collection]({**value, "id": item_id})
            before = records[index[item_id]] if item_id in index else None
            if before is not None:
                records[index[item_id]] = record
            else:
                index[item_id] = len(records)
                records.append(record)
            if collection == KEY_APPOINTMENTS:
                # Its history comes with it: no «Modificata» written here.
                if isinstance(snap, dict):
                    snap[item_id] = self.coordinator._history_values(record)
                # Checked for a clash only when it is new or moved.
                if before is None or any(before.get(f) != record.get(f) for f in _SLOT_FIELDS):
                    written.append(item_id)
            items[key] = [digest(record), ts, (items.get(key) or [0, 0, 0])[2], "r"]
        return written

    def mark_conflicts(self, appointment_ids: list[str]) -> int:
        """Two bookings of one operator in the same hour, one from each side.

        Both stay; the one that came from the other side carries the note, so
        the desk sees it in the agenda and in Impostazioni › Collegamento.
        """
        if not appointment_ids:
            return 0
        appointments = self.coordinator.appointments
        by_id = {a["id"]: a for a in appointments}
        marked = 0
        for item_id in appointment_ids:
            mine = by_id.get(item_id)
            if mine is None or not occupies_slot(mine) or not mine.get("operator_id"):
                continue
            start = dt_util.parse_datetime(str(mine.get("start") or ""))
            end = dt_util.parse_datetime(str(mine.get("end") or ""))
            if start is None or end is None:
                continue
            for other in appointments:
                if other is mine or other.get("operator_id") != mine.get("operator_id") or not occupies_slot(other):
                    continue
                if other.get("batch_id") and other.get("batch_id") == mine.get("batch_id"):
                    continue
                o_start = dt_util.parse_datetime(str(other.get("start") or ""))
                o_end = dt_util.parse_datetime(str(other.get("end") or ""))
                if o_start is None or o_end is None or not (o_start < end and o_end > start):
                    continue
                # One mark per clash, on the same booking on both sides.
                target, twin = (mine, other) if mine["id"] > other["id"] else (other, mine)
                note = f"Stessa operatrice alla stessa ora di {twin.get('code') or 'un altro appuntamento'}"
                if not target.get("sync_conflict"):
                    target["sync_conflict"] = note
                    marked += 1
                break
        return marked

    def conflicts(self) -> list[dict[str, Any]]:
        """The appointments marked as a conflict, for the card."""
        out = []
        for appointment in self.coordinator.appointments:
            if appointment.get("sync_conflict"):
                payload = self.coordinator.appointment_payload(appointment)
                out.append({
                    "id": appointment["id"],
                    "code": appointment.get("code") or "",
                    "start_local": payload.get("start_local") or "",
                    "client": ((payload.get("client") or {}).get("full_name")) or "",
                    "operator": ((payload.get("operator") or {}).get("name")) or "",
                    "treatment": ((payload.get("treatment") or {}).get("name")) or "",
                    "note": appointment["sync_conflict"],
                })
        return sorted(out, key=lambda c: c["start_local"])

    def _adopt_sender(self, sender: Any) -> None:
        """The newer choice of who sends the automatic messages wins."""
        if not isinstance(sender, dict) or not sender.get("who"):
            return
        mine = self.state.get("sender") or {}
        if str(sender.get("at") or "") > str(mine.get("at") or ""):
            who = str(sender["who"])
            # «The other one» chosen there, before it knew this side's name.
            if who == "peer":
                who = self.instance
            self.state["sender"] = {"who": who, "at": str(sender.get("at") or "")}

    def _peer(self, instance: Any) -> None:
        """Remember the other side; a new one (reset) starts from zero."""
        instance = str(instance or "")
        if instance and instance != self.state.get("peer_instance"):
            if self.state.get("peer_instance"):
                _LOGGER.warning("Spa Booking collegato cambiato: si risincronizza tutto")
            self.state["peer_instance"] = instance
            self.state["recv_seq"] = 0
            self.state["sent_ack"] = 0

    async def _async_apply_and_save(self, changes: list[dict[str, Any]]) -> int:
        """Apply under the data lock and save; return how many were written."""
        if not changes:
            return 0
        coordinator = self.coordinator
        async with coordinator._lock:
            self._applying = True
            try:
                written = self.apply(changes)
                self.mark_conflicts(written)
                await coordinator._async_save()
            finally:
                self._applying = False
        return len(changes)

    # ------------------------------------------------- server side (HTTP)

    async def async_handle(self, body: dict[str, Any]) -> dict[str, Any]:
        """Answer the other side's call."""
        op = str(body.get("op") or "exchange")
        self._peer(body.get("instance"))
        self.state["peer_version"] = str(body.get("version") or "")
        self._adopt_sender(body.get("sender"))
        now = dt_util.utcnow().isoformat(timespec="seconds")
        if op == "hello":
            result: dict[str, Any] = {}
        elif op == "snapshot":
            result = {"items": self.snapshot(), "seq": int(self.state["seq"])}
            self.state["sent_ack"] = int(self.state["seq"])
        elif op == "replace":
            await self._async_replace(list(body.get("items") or []))
            self.state["recv_seq"] = int(body.get("seq") or 0)
            self.state["sent_ack"] = int(self.state["seq"])
            result = {}
        else:
            incoming = list(body.get("changes") or [])
            self.state["last_in"] = await self._async_apply_and_save(incoming)
            self.state["recv_seq"] = max(int(self.state["recv_seq"]), int(body.get("upto") or 0))
            since = int(body.get("since") or 0)
            self.state["sent_ack"] = since
            changes, upto, more = self.changes_since(since)
            self.state["last_out"] = len(changes)
            result = {"changes": changes, "upto": upto, "more": more}
        self.state["last_ok"] = now
        self.state["last_error"] = ""
        self._save_state()
        return {"ok": True, "instance": self.instance, "recv": int(self.state["recv_seq"]),
                "sender": self.state.get("sender") or {}, "version": _my_version(), **result}

    async def _async_replace(self, items: list[dict[str, Any]]) -> None:
        """Everything here becomes what came from the other side."""
        coordinator = self.coordinator
        async with coordinator._lock:
            self._applying = True
            try:
                data = coordinator._data
                by_collection: dict[str, list[dict[str, Any]]] = {c: [] for c in COLLECTIONS}
                settings = data.get(KEY_SETTINGS) or {}
                for change in items:
                    collection = str(change.get("c") or "")
                    value = change.get("v")
                    if collection == SETTINGS:
                        if shared_setting(str(change.get("id") or "")):
                            settings[str(change["id"])] = value
                    elif collection in by_collection and isinstance(value, dict):
                        by_collection[collection].append(
                            COLLECTIONS[collection]({**value, "id": str(change.get("id") or "")})
                        )
                for collection, records in by_collection.items():
                    data[collection] = records
                coordinator._history_snap = {
                    a["id"]: coordinator._history_values(a) for a in data[KEY_APPOINTMENTS]
                }
                ts = {(str(c.get("c")), str(c.get("id"))): str(c.get("ts") or "") for c in items}
                now = dt_util.utcnow().isoformat()
                self.state["items"] = {
                    key: [digest(value), ts.get(tuple(key.split("\t", 1)), now), 0, "r"]
                    for key, value in self._records().items()
                }
                self.state["indexed"] = True
                await coordinator._async_save()
            finally:
                self._applying = False

    # ------------------------------------------------- client side (calls)

    async def _async_post(self, body: dict[str, Any]) -> dict[str, Any]:
        url = str(self.state.get("peer_url") or "").rstrip("/") + SYNC_URL
        session = async_get_clientsession(self.hass)
        payload = {"instance": self.instance, "sender": self.state.get("sender") or {}, "version": _my_version(), **body}
        try:
            async with session.post(
                url, json=payload, timeout=TIMEOUT,
                headers={"Authorization": f"Bearer {self.state.get('peer_key') or ''}"},
            ) as response:
                if response.status == 401:
                    raise ValidationError("Chiave non accettata dall'altro Spa Booking")
                if response.status == 404:
                    raise ValidationError("All'indirizzo non risponde uno Spa Booking con il collegamento attivo")
                if response.status >= 400:
                    raise ValidationError(f"L'altro Spa Booking ha risposto con l'errore {response.status}")
                answer = await response.json(content_type=None)
        except (ClientError, asyncio.TimeoutError, ValueError) as err:
            raise ValidationError(f"Altro Spa Booking non raggiungibile ({err.__class__.__name__})") from err
        if not isinstance(answer, dict) or not answer.get("ok"):
            raise ValidationError(str((answer or {}).get("error") or "Risposta non valida"))
        self._peer(answer.get("instance"))
        self._adopt_sender(answer.get("sender"))
        self.state["peer_version"] = str(answer.get("version") or "")
        return answer

    async def async_sync(self) -> dict[str, Any]:
        """One round with the other side: send ours, take theirs, until both are done."""
        if not self.connects:
            return {"ok": False, "error": "Nessun Spa Booking collegato"}
        async with self._running:
            self.state["last_try"] = dt_util.utcnow().isoformat(timespec="seconds")
            sent = received = 0
            try:
                for _ in range(MAX_ROUNDS):
                    outgoing, upto, more_out = self.changes_since(int(self.state["sent_ack"]))
                    answer = await self._async_post({
                        "op": "exchange", "since": int(self.state["recv_seq"]),
                        "changes": outgoing, "upto": upto,
                    })
                    sent += len(outgoing)
                    self.state["sent_ack"] = max(int(self.state["sent_ack"]), int(answer.get("recv") or 0))
                    incoming = list(answer.get("changes") or [])
                    received += await self._async_apply_and_save(incoming)
                    self.state["recv_seq"] = max(int(self.state["recv_seq"]), int(answer.get("upto") or 0))
                    if not more_out and not answer.get("more"):
                        break
            except ValidationError as err:
                self.state["last_error"] = str(err)
                self._save_state()
                return {"ok": False, "error": str(err), "sent": sent, "received": received}
            self.state["last_ok"] = self.state["last_try"]
            self.state["last_error"] = ""
            self.state["last_in"], self.state["last_out"] = received, sent
            self._save_state()
        return {"ok": True, "sent": sent, "received": received}

    # ------------------------------------------------ timers

    def _schedule_push(self) -> None:
        if self._push is not None or self.hass is None:
            return

        async def _fire(_now: Any) -> None:
            self._push = None
            await self._async_quiet_sync()

        try:
            self._push = async_call_later(self.hass, PUSH_DELAY, _fire)
        except Exception:  # noqa: BLE001 - no loop (tests): the poll will catch up
            self._push = None

    async def _async_quiet_sync(self) -> None:
        try:
            await self.async_sync()
        except Exception:  # noqa: BLE001 - a broken round must not stop the timer
            _LOGGER.exception("Sincronizzazione con l'altro Spa Booking non riuscita")

    def async_start(self) -> Callable[[], None]:
        async def _tick(_now: Any) -> None:
            if self.connects:
                await self._async_quiet_sync()

        self._unsub = async_track_time_interval(self.hass, _tick, timedelta(seconds=POLL_SECONDS))
        return self.async_stop

    def async_stop(self) -> None:
        if self._unsub is not None:
            self._unsub()
            self._unsub = None
        if self._push is not None:
            self._push()
            self._push = None

    # ------------------------------------------------ the card's actions

    def status(self) -> dict[str, Any]:
        state = self.state
        sender = state.get("sender") or {}
        return {
            "active": self.active,
            "connects": self.connects,
            "listens": self.listens,
            "peer_url": state.get("peer_url") or "",
            "key_hint": state.get("key_hint") or "",
            "key_created": state.get("key_created") or "",
            "sender_here": self.is_sender(),
            "sender_chosen": bool(sender.get("who")),
            "last_ok": state.get("last_ok") or "",
            "last_try": state.get("last_try") or "",
            "last_error": state.get("last_error") or "",
            "last_in": int(state.get("last_in") or 0),
            "last_out": int(state.get("last_out") or 0),
            "pending": self.pending() if self.connects else 0,
            "linked": bool(state.get("peer_instance")),
            "conflicts": self.conflicts(),
        }

    def _start_tracking(self) -> None:
        """Index everything as it is now (the first time the link is made)."""
        if not self.state.get("indexed"):
            self.note_local()

    def new_link_key(self) -> str:
        key, digest_ = new_key()
        self.state["key_hash"] = digest_
        self.state["key_hint"] = key[-4:]
        self.state["key_created"] = dt_util.utcnow().isoformat(timespec="seconds")
        self._start_tracking()
        self._save_state()
        return key

    def revoke_key(self) -> None:
        self.state["key_hash"] = self.state["key_hint"] = self.state["key_created"] = ""
        self._stop_if_alone()
        self._save_state()

    def _stop_if_alone(self) -> None:
        if not self.active:
            # Nothing linked: the index starts again at the next link.
            self.state.update(items={}, indexed=False, recv_seq=0, sent_ack=0, peer_instance="",
                              sender={"who": "", "at": ""}, last_ok="", last_error="")

    def _choose_sender(self, who: str) -> None:
        previous = self.state.get("sender") or {}
        at = _after(dt_util.utcnow().isoformat(), [None, str(previous.get("at") or ""), 0, "l"])
        self.state["sender"] = {"who": who, "at": at}

    def set_sender(self, here: bool) -> None:
        """Choose who sends the automatic messages; told to the other at the next call."""
        peer = str(self.state.get("peer_instance") or "")
        self._choose_sender(self.instance if here else (peer or "peer"))
        self._save_state()

    async def async_connect(self, url: str, key: str, mode: str, sender_here: bool) -> dict[str, Any]:
        """Link to the other side and make the first exchange."""
        url = str(url or "").strip().rstrip("/")
        if not url.startswith(("http://", "https://")):
            raise ValidationError("Scrivi l'indirizzo completo, con http:// o https://")
        key = str(key or "").strip() or str(self.state.get("peer_key") or "")
        if not key:
            raise ValidationError("Incolla la chiave creata nell'altro Spa Booking")
        previous = (self.state.get("peer_url"), self.state.get("peer_key"))
        self.state["peer_url"], self.state["peer_key"] = url, key
        try:
            answer = await self._async_post({"op": "hello"})
        except ValidationError:
            self.state["peer_url"], self.state["peer_key"] = previous
            raise
        if answer.get("instance") == self.instance:
            self.state["peer_url"], self.state["peer_key"] = previous
            raise ValidationError("L'indirizzo è quello di questo stesso Spa Booking")
        self._start_tracking()
        # The choice made here wins over the other's: it is the newest.
        self._choose_sender(self.instance if sender_here else str(answer.get("instance") or ""))
        if mode == "pull":
            snap = await self._async_post({"op": "snapshot"})
            await self._async_replace(list(snap.get("items") or []))
            self.state["recv_seq"] = int(snap.get("seq") or 0)
            self.state["sent_ack"] = int(self.state["seq"])
        elif mode == "push":
            await self._async_post({"op": "replace", "items": self.snapshot(), "seq": int(self.state["seq"])})
            self.state["sent_ack"] = int(self.state["seq"])
        self._save_state()
        result = await self.async_sync()
        return {**result, "status": self.status()}

    def disconnect(self) -> None:
        self.state["peer_url"] = self.state["peer_key"] = ""
        self._stop_if_alone()
        self._save_state()

    async def async_resolve(self, appointment_id: str) -> None:
        coordinator = self.coordinator
        async with coordinator._lock:
            for appointment in coordinator.appointments:
                if appointment["id"] == appointment_id and appointment.get("sync_conflict"):
                    appointment["sync_conflict"] = ""
                    await coordinator._async_save()
                    return
        raise ValidationError("Conflitto non trovato")


class SpaBookingSyncView(HomeAssistantView):
    """Where the other Spa Booking calls: its key in Authorization: Bearer."""

    url = SYNC_URL
    name = "api:spa_booking:sync"
    requires_auth = False

    async def post(self, request: web.Request) -> web.Response:
        from .public import RATE_LIMITER, _bearer

        coordinator = request.app[KEY_HASS].data.get(DOMAIN)
        engine = getattr(coordinator, "sync", None)
        if engine is None or not engine.listens:
            return web.Response(status=404, text="Not found")
        if not engine.key_ok(_bearer(request)):
            if not RATE_LIMITER.allow("sync", str(request.remote or "")):
                return self.json({"ok": False, "error": "Troppe richieste"}, status_code=429)
            return self.json({"ok": False, "error": "Chiave non valida"}, status_code=401)
        try:
            body = json.loads(await request.text() or "{}")
            if not isinstance(body, dict):
                raise ValueError
        except ValueError:
            return self.json({"ok": False, "error": "Corpo non valido"}, status_code=400)
        try:
            return self.json(await engine.async_handle(body))
        except ValidationError as err:
            return self.json({"ok": False, "error": str(err)}, status_code=400)
        except Exception:  # noqa: BLE001
            _LOGGER.exception("Sincronizzazione ricevuta non riuscita")
            return self.json({"ok": False, "error": "Errore interno"}, status_code=500)

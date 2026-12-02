"""WhatsApp through Gestione Hotel (3.25.0), against a small fake Gestione Hotel."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace
from typing import Any

import pytest
from aiohttp import ClientSession, web

from custom_components.spa_booking import gh_bridge
from custom_components.spa_booking.normalize import _norm_settings
from custom_components.spa_booking.waha import WahaError

from .conftest import run

KEY = "ghwa_prova"


class _Inbound:
    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []

    async def async_handle_event(self, data: dict[str, Any]) -> None:
        self.events.append(data)


class _FakeGh:
    """The few API calls of Gestione Hotel that Spa Booking uses."""

    def __init__(self) -> None:
        self.sent: list[dict[str, Any]] = []
        self.queue: list[dict[str, Any]] = []
        self.seq = 10
        self.state = "connected"
        app = web.Application()
        app.router.add_get("/api/spa/whatsapp/status", self.status)
        app.router.add_get("/api/spa/whatsapp/events", self.events)
        app.router.add_post("/api/spa/whatsapp/send/text", self.send)
        app.router.add_post("/api/spa/whatsapp/send/image", self.send)
        app.router.add_post("/api/spa/whatsapp/send/document", self.send)
        app.router.add_get("/api/spa/whatsapp/media", self.media)
        app.router.add_get("/api/spa/whatsapp/lid", self.lid)
        self.app = app

    def _ok(self, request: web.Request) -> None:
        if request.headers.get("Authorization") != f"Bearer {KEY}":
            raise web.HTTPUnauthorized()

    async def status(self, request: web.Request) -> web.Response:
        self._ok(request)
        return web.json_response({"state": self.state, "label": "x", "phone": "390925992446", "version": "Gestione Hotel 0.27.0"})

    async def events(self, request: web.Request) -> web.Response:
        self._ok(request)
        after = int(request.query.get("after", "-1"))
        if after < 0:
            return web.json_response({"events": [], "last": self.seq})
        for _ in range(int(request.query.get("wait", "0")) * 10):
            if any(e["seq"] > after for e in self.queue):
                break
            await asyncio.sleep(0.1)
        evs = [e for e in self.queue if e["seq"] > after]
        return web.json_response({"events": evs, "last": evs[-1]["seq"] if evs else after})

    async def send(self, request: web.Request) -> web.Response:
        self._ok(request)
        body = await request.json()
        self.sent.append({"path": request.path, **body})
        if body.get("chat_id") == "0@c.us":
            return web.json_response({"sent": False, "error": "Numero non valido"})
        return web.json_response({"sent": True, "message_id": f"true_{body['chat_id']}_M{len(self.sent)}"})

    async def media(self, request: web.Request) -> web.Response:
        self._ok(request)
        return web.Response(body=b"JPEG", content_type="image/jpeg")

    async def lid(self, request: web.Request) -> web.Response:
        self._ok(request)
        return web.json_response({"chat_id": "393331112222@c.us"})

    def push(self, event: dict[str, Any]) -> None:
        self.seq += 1
        self.queue.append({**event, "seq": self.seq})


async def _serve(fake: _FakeGh) -> tuple[web.AppRunner, str]:
    runner = web.AppRunner(fake.app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    port = site._server.sockets[0].getsockname()[1]
    return runner, f"http://127.0.0.1:{port}/"


def _hass() -> Any:
    loop = asyncio.get_running_loop()
    return SimpleNamespace(async_create_background_task=lambda coro, name: loop.create_task(coro))


async def _wait_for(predicate, limit: float = 10) -> None:
    deadline = asyncio.get_running_loop().time() + limit
    while not predicate():
        if asyncio.get_running_loop().time() > deadline:
            raise AssertionError("timeout")
        await asyncio.sleep(0.05)


def test_settings_keep_the_choice() -> None:
    s = _norm_settings({"whatsapp_engine": "gestione_hotel", "gh_url": " http://127.0.0.1:8000/ ", "gh_key": " k "})
    assert (s["whatsapp_engine"], s["gh_url"], s["gh_key"]) == ("gestione_hotel", "http://127.0.0.1:8000", "k")
    assert _norm_settings({"whatsapp_engine": "waha"})["whatsapp_engine"] == "integrated"
    assert _norm_settings({})["whatsapp_engine"] == "integrated"


def test_bridge_sends_and_receives(monkeypatch: pytest.MonkeyPatch) -> None:
    async def scenario() -> None:
        fake = _FakeGh()
        runner, url = await _serve(fake)
        session = ClientSession()
        monkeypatch.setattr(gh_bridge, "async_get_clientsession", lambda hass: session)
        monkeypatch.setattr(gh_bridge, "WAIT", 1)
        inbound = _Inbound()
        bridge = gh_bridge.GhBridge(_hass(), inbound, url, KEY)
        try:
            await bridge.async_start()
            await _wait_for(lambda: bridge.state == "connected")
            status = await bridge.async_status()
            assert status["state"] == "connected" and status["via"] == "gestione_hotel"
            assert status["label"] == "Connesso tramite Gestione Hotel"
            assert (await bridge.async_get_server()).engine == "Gestione Hotel"

            result = await bridge.async_send_text("393331112222@c.us", "Le confermiamo il percorso spa")
            assert result == {"sent": True, "message_id": "true_393331112222@c.us_M1", "error": ""}
            assert fake.sent[-1]["path"].endswith("/send/text") and fake.sent[-1]["text"] == "Le confermiamo il percorso spa"
            refused = await bridge.async_send_text("0@c.us", "x")
            assert refused["sent"] is False and refused["error"] == "Numero non valido"
            await bridge.async_send_file("393331112222@c.us", b"%PDF", mimetype="application/pdf", filename="listino.pdf")
            assert fake.sent[-1]["path"].endswith("/send/document") and fake.sent[-1]["filename"] == "listino.pdf"
            await bridge.async_send_file("393331112222@c.us", b"JPG", mimetype="image/jpeg", filename="v.jpg", caption="Voucher")
            assert fake.sent[-1]["path"].endswith("/send/image") and fake.sent[-1]["caption"] == "Voucher"

            # Messages that arrive go to the inbound handler, with Spa Booking's session name.
            fake.push({"event": "message", "session": "default", "id": "e1",
                       "payload": {"from": "393331112222@c.us", "fromMe": False, "body": "Confermo"}})
            fake.push({"event": "message.reaction", "session": "default", "id": "e2",
                       "payload": {"from": "393331112222@c.us", "fromMe": False, "reaction": {"text": "👍"}}})
            fake.push({"event": "message.ack", "session": "default", "payload": {}})
            await _wait_for(lambda: len(inbound.events) == 2)
            assert [e["event"] for e in inbound.events] == ["message", "message.reaction"]
            assert all(e["session"] == "spa" for e in inbound.events)
            await asyncio.sleep(1.5)
            assert len(inbound.events) == 2, "nothing twice"

            assert await bridge.async_fetch_media({"url": "http://127.0.0.1:3000/api/files/a.jpeg"}) == (b"JPEG", "image/jpeg")
            assert await bridge.async_resolve_lid("1@lid") == "393331112222@c.us"
            with pytest.raises(WahaError, match="Gestione Hotel"):
                await bridge.async_pair_start()
            with pytest.raises(WahaError, match="Gestione Hotel"):
                await bridge.async_logout()
        finally:
            await bridge.async_stop()
            assert bridge.state == "stopped"
            await session.close()
            await runner.cleanup()

    run(scenario())


def test_wrong_key_and_missing_server(monkeypatch: pytest.MonkeyPatch) -> None:
    async def scenario() -> None:
        fake = _FakeGh()
        runner, url = await _serve(fake)
        session = ClientSession()
        monkeypatch.setattr(gh_bridge, "async_get_clientsession", lambda hass: session)
        try:
            bridge = gh_bridge.GhBridge(_hass(), _Inbound(), url, "sbagliata")
            status = await bridge.async_status()
            assert status["state"] == "unauthorized" and "chiave" in status["detail"]
            await bridge.async_start()
            await _wait_for(lambda: bridge.state == "unauthorized")
            await bridge.async_stop()

            nowhere = gh_bridge.GhBridge(_hass(), _Inbound(), "http://127.0.0.1:9", KEY)
            assert (await nowhere.async_status())["state"] == "missing"
            empty = gh_bridge.GhBridge(_hass(), _Inbound(), "", "")
            await empty.async_start()
            assert empty.state == "missing" and not empty.running
        finally:
            await session.close()
            await runner.cleanup()

    run(scenario())


def test_coordinator_switches_connection(monkeypatch: pytest.MonkeyPatch) -> None:
    from .conftest import build_coordinator

    started: list[str] = []

    class _Fake:
        def __init__(self, kind: str, *args: Any) -> None:
            self.kind = kind
            self.listeners: list[Any] = []
            self.url = (args[2] if len(args) > 2 else "").rstrip("/")
            self.key = args[3] if len(args) > 3 else ""

        async def async_start(self) -> None:
            started.append(self.kind)

        async def async_stop(self) -> None:
            started.append(f"stop {self.kind}")

    class _Gh(_Fake):
        def __init__(self, *args: Any) -> None:
            super().__init__("gh", *args)

    class _Wa(_Fake):
        def __init__(self, *args: Any) -> None:
            super().__init__("wa", *args)

    from custom_components.spa_booking import coordinator as coordinator_module

    monkeypatch.setattr(coordinator_module, "GhBridge", _Gh)
    monkeypatch.setattr(coordinator_module, "WaBridge", _Wa)
    coordinator = build_coordinator()

    async def scenario() -> None:
        await coordinator.async_apply_whatsapp_engine()
        assert started == ["wa"] and coordinator.whatsapp_engine == "integrated"
        await coordinator.async_update_settings(whatsapp_engine="gestione_hotel", gh_url="http://127.0.0.1:8000", gh_key="k1")
        assert started == ["wa", "stop wa", "gh"] and coordinator.wa_bridge.key == "k1"
        # an empty key keeps the saved one; the same address and key do not restart
        await coordinator.async_update_settings(gh_key="", gh_url="http://127.0.0.1:8000")
        assert started == ["wa", "stop wa", "gh"]
        await coordinator.async_update_settings(gh_key="k2")
        assert started[-2:] == ["stop gh", "gh"] and coordinator.wa_bridge.key == "k2"
        await coordinator.async_update_settings(whatsapp_engine="integrated")
        assert started[-2:] == ["stop gh", "wa"]

    run(scenario())

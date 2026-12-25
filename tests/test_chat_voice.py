"""3.32.0: voice messages recorded in the card."""

from __future__ import annotations

import base64
import shutil

from custom_components.spa_booking import coordinator as coordinator_module

from .conftest import run


class VoiceClient:
    def __init__(self) -> None:
        self.voices = []
        self.files = []

    async def async_send_voice(self, chat_id, data):
        self.voices.append((chat_id, data))
        return {"sent": True, "message_id": "true_39347@c.us_VOICE"}

    async def async_send_file(self, chat_id, data, *, mimetype, filename, caption=""):
        self.files.append((chat_id, mimetype, filename))
        return {"sent": True, "message_id": "true_39347@c.us_FILE"}


def _setup(coordinator, monkeypatch, tmp_path):
    monkeypatch.setattr(coordinator, "_media_dir", lambda: str(tmp_path))
    client = VoiceClient()
    monkeypatch.setattr(type(coordinator), "waha", property(lambda self: client))
    return client


def test_ogg_goes_as_a_voice_message(coordinator, monkeypatch, tmp_path, freeze) -> None:
    freeze("2026-12-25 10:00")
    client = _setup(coordinator, monkeypatch, tmp_path)
    data = base64.b64encode(b"OggS fake opus").decode()
    result = run(coordinator.async_send_chat_file("+39 347 1234567", data, "audio/ogg", "vocale.ogg", voice=True))
    assert result["sent"] and client.voices == [("393471234567@c.us", b"OggS fake opus")] and not client.files
    chat = next(c for c in coordinator.whatsapp_chats() if c["chat_id"] == "393471234567@c.us")
    last = chat["messages"][-1]
    assert last["media"]["mimetype"] == "audio/ogg" and last["ids"] == ["true_39347@c.us_VOICE"]


def test_webm_without_ffmpeg_goes_as_a_file(coordinator, monkeypatch, tmp_path, freeze) -> None:
    freeze("2026-12-25 10:00")
    client = _setup(coordinator, monkeypatch, tmp_path)
    monkeypatch.setattr(shutil, "which", lambda name: None)
    data = base64.b64encode(b"\x1aE\xdf\xa3 webm").decode()
    run(coordinator.async_send_chat_file("+39 347 1234567", data, "audio/webm", "vocale.webm", voice=True))
    assert not client.voices and client.files == [("393471234567@c.us", "audio/webm", "vocale.webm")]


def test_webm_is_converted_when_ffmpeg_is_there(monkeypatch) -> None:
    calls = {}

    class Process:
        returncode = 0

        async def communicate(self, data):
            calls["input"] = data
            return b"OggS converted", b""

    async def exec_(*args, **kwargs):
        calls["args"] = args
        return Process()

    import asyncio

    monkeypatch.setattr(shutil, "which", lambda name: "/usr/bin/ffmpeg")
    monkeypatch.setattr(asyncio, "create_subprocess_exec", exec_)
    data, mimetype = run(coordinator_module._async_voice_ogg(b"webm", "audio/webm"))
    assert (data, mimetype) == (b"OggS converted", "audio/ogg")
    assert "libopus" in calls["args"] and calls["input"] == b"webm"

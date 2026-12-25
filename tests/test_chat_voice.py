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

    async def async_send_voice(self, chat_id, data, seconds=0, waveform=b""):
        self.voices.append((chat_id, data))
        self.shape = (seconds, waveform)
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
    monkeypatch.setattr(shutil, "which", lambda name: None)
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
    # 3.32.2: as WhatsApp records them, one channel at 16 kHz.
    args = list(calls["args"])
    assert args[args.index("-ar") + 1] == "16000" and args[args.index("-ac") + 1] == "1"
    assert "-avoid_negative_ts" in args


def _fake_ffmpeg(monkeypatch, output):
    import asyncio

    class Process:
        returncode = 0

        async def communicate(self, data):
            return output(data), b""

    async def exec_(*args, **kwargs):
        Process.args = args
        return Process()

    monkeypatch.setattr(shutil, "which", lambda name: "/usr/bin/ffmpeg")
    monkeypatch.setattr(asyncio, "create_subprocess_exec", exec_)


def test_voice_shape_has_seconds_and_64_bars(monkeypatch) -> None:
    import struct

    # 3 seconds at 8 kHz: quiet first half, loud second half.
    samples = [100] * 12000 + [-8000] * 12000
    _fake_ffmpeg(monkeypatch, lambda data: struct.pack(f"<{len(samples)}h", *samples))
    shape = run(coordinator_module._async_voice_shape(b"OggS"))
    assert shape["seconds"] == 3 and len(shape["waveform"]) == 64
    assert shape["waveform"][0] == 1 and shape["waveform"][-1] == 100


def test_voice_goes_with_its_shape(coordinator, monkeypatch, tmp_path, freeze) -> None:
    import struct

    freeze("2026-12-25 10:00")
    client = _setup(coordinator, monkeypatch, tmp_path)
    pcm = struct.pack("<16000h", *([2000] * 16000))
    _fake_ffmpeg(monkeypatch, lambda data: b"OggS 16k" if data.startswith(b"\x1aE") else pcm)
    data = base64.b64encode(b"\x1aE\xdf\xa3 webm").decode()
    run(coordinator.async_send_chat_file("+39 347 1234567", data, "audio/webm", "vocale.webm", voice=True))
    assert client.voices == [("393471234567@c.us", b"OggS 16k")]
    assert client.shape == (2, bytes([100] * 64))


def test_voice_without_ffmpeg_goes_without_shape(monkeypatch) -> None:
    monkeypatch.setattr(shutil, "which", lambda name: None)
    assert run(coordinator_module._async_voice_shape(b"OggS")) == {}

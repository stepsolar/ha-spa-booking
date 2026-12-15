"""3.29.0: the masseuse's note and the reception's; «Elimina per tutti»."""

from __future__ import annotations

import pytest

from custom_components.spa_booking import messaging
from custom_components.spa_booking.exceptions import ValidationError
from custom_components.spa_booking.waha import _message_id

from .conftest import run

MASSAGE = "trt_massaggio_relax_90"


def _reachable(coordinator):
    maria = coordinator.operators[0]
    maria["notify_on_create"] = True
    maria["whatsapp_chat_id"] = "393330000000@c.us"
    return maria


def _to_maria(sent):
    return [m["message"] for m in sent if m["chat_id"] == "393330000000@c.us"]


def test_the_masseuse_gets_her_note_and_never_the_reception_one(coordinator, sent, freeze) -> None:
    freeze("2026-12-15 08:00")
    maria = _reachable(coordinator)
    booked = run(coordinator.async_create_appointment(
        treatment_id=MASSAGE, start="2026-12-17T10:00:00+01:00", first_name="Anna", phone="333 1234567",
        operator_ids=[maria["id"]], notes="paga in camera, cliente difficile", operator_notes="schiena delicata"))
    stored = next(a for a in coordinator.appointments if a["id"] == booked["id"])
    assert stored["operator_notes"] == "schiena delicata" and stored["notes"] == "paga in camera, cliente difficile"
    messages = _to_maria(sent)
    assert messages and all("schiena delicata" in m for m in messages[:1])
    assert not any("paga in camera" in m for m in messages)
    payload = coordinator.appointment_payload(stored)
    for kind in ("op_new_message", "op_assigned_message", "op_changed_message", "op_offer_message"):
        text = coordinator.format_operator_message(kind, payload)
        assert "paga in camera" not in text
    assert "paga in camera" not in coordinator.format_appointment(payload, "Appuntamento")
    assert "Note: schiena delicata" in coordinator.format_appointment(payload, "Appuntamento")


def test_a_changed_note_reaches_her(coordinator, sent, freeze) -> None:
    freeze("2026-12-15 08:00")
    maria = _reachable(coordinator)
    booked = run(coordinator.async_create_appointment(
        treatment_id=MASSAGE, start="2026-12-17T10:00:00+01:00", first_name="Anna", phone="333 1234567",
        operator_id=maria["id"]))
    stored = next(a for a in coordinator.appointments if a["id"] == booked["id"])
    stored["offer_state"] = ""
    sent.clear()
    # The reception's note alone: she is not bothered.
    run(coordinator.async_update_appointment(booked["id"], notes="solo per noi"))
    assert not _to_maria(sent)
    run(coordinator.async_update_appointment(booked["id"], operator_notes="olio senza profumo"))
    messages = _to_maria(sent)
    assert len(messages) == 1 and messages[0].startswith("Appuntamento modificato") and "olio senza profumo" in messages[0]
    assert "solo per noi" not in messages[0]
    # Left out, the note stays.
    run(coordinator.async_update_appointment(booked["id"], notes="altra"))
    assert next(a for a in coordinator.appointments if a["id"] == booked["id"])["operator_notes"] == "olio senza profumo"


def test_requests_and_groups_keep_the_note(coordinator, freeze) -> None:
    freeze("2026-12-15 08:00")
    request = run(coordinator.async_create_request(
        first_name="Rita", phone="+39 347 3333333", date="2026-12-18", people=1,
        entries=[{"treatment_id": MASSAGE, "time": "10:00"}], notes="reception", operator_notes="per lei"))
    request = request.get("request", request)
    stored = next(r for r in coordinator.requests if r["id"] == request["id"])
    assert stored["operator_notes"] == "per lei" and stored["notes"] == "reception"
    booked = run(coordinator.async_create_bookings([{"treatment_id": MASSAGE, "entries": [{
        "start": "2026-12-18T15:00:00", "first_name": "Ugo", "phone": "333 7654321", "person": 0,
        "operator_ids": [coordinator.operators[0]["id"]], "operator_notes": "cervicale"}]}]))["appointments"]
    assert next(a for a in coordinator.appointments if a["id"] == booked[0]["id"])["operator_notes"] == "cervicale"


class _Client:
    def __init__(self, ok=True):
        self.calls = []
        self.ok = ok

    async def async_delete_message(self, chat_id, message_id):
        self.calls.append((chat_id, message_id))
        return {"deleted": self.ok, "error": "" if self.ok else "troppo tardi"}


def _sent_message(coordinator, monkeypatch, ids=("true_393471234567@c.us_AAA",)):
    async def deliver(hass, chat_id, message, blocking=True, waha=None):
        return {"channel": "whatsapp", "chat_id": chat_id, "sent": True, "parts": len(ids),
                "message_ids": list(ids), "error": ""}

    monkeypatch.setattr(messaging, "async_deliver_whatsapp", deliver)
    remove = messaging.add_sent_listener(coordinator.record_outgoing_whatsapp)
    try:
        run(messaging.async_send_whatsapp(None, "393471234567@c.us", "Messaggio sbagliato"))
    finally:
        remove()
    return next(c for c in coordinator.whatsapp_chats() if c["chat_id"] == "393471234567@c.us")["messages"][-1]


def test_delete_for_everyone(coordinator, monkeypatch, freeze) -> None:
    freeze("2026-12-15 10:00")
    message = _sent_message(coordinator, monkeypatch, ids=("true_393471234567@c.us_AAA", "true_393471234567@c.us_BBB"))
    assert message["ids"] == ["true_393471234567@c.us_AAA", "true_393471234567@c.us_BBB"]
    client = _Client()
    coordinator.wa_bridge = client
    result = run(coordinator.async_delete_whatsapp_message("393471234567@c.us", "true_393471234567@c.us_AAA"))
    assert result["deleted"] and client.calls == [
        ("393471234567@c.us", "true_393471234567@c.us_AAA"), ("393471234567@c.us", "true_393471234567@c.us_BBB")]
    assert message["deleted_at"] and message["text"] == "Messaggio sbagliato"
    with pytest.raises(ValidationError, match="già eliminato"):
        run(coordinator.async_delete_whatsapp_message("393471234567@c.us", "true_393471234567@c.us_AAA"))


def test_delete_limits(coordinator, monkeypatch, freeze) -> None:
    freeze("2026-12-15 10:00")
    message = _sent_message(coordinator, monkeypatch)
    client = _Client(ok=False)
    coordinator.wa_bridge = client
    with pytest.raises(ValidationError, match="troppo tardi"):
        run(coordinator.async_delete_whatsapp_message("393471234567@c.us", message["ids"][0]))
    assert not message.get("deleted_at")
    with pytest.raises(ValidationError, match="non trovato"):
        run(coordinator.async_delete_whatsapp_message("393471234567@c.us", "sconosciuto"))
    freeze("2026-12-17 11:00")
    client.ok = True
    with pytest.raises(ValidationError, match="2 giorni"):
        run(coordinator.async_delete_whatsapp_message("393471234567@c.us", message["ids"][0]))


def test_waha_full_message_id() -> None:
    assert _message_id({"id": {"fromMe": True, "id": "3EB0", "_serialized": "true_39333@c.us_3EB0"}}) == "true_39333@c.us_3EB0"
    assert _message_id({"id": "true_39333@c.us_3EB0"}) == "true_39333@c.us_3EB0"

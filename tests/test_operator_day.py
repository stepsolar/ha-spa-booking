"""3.26.0: each operator gets her massages of the day at one time for all."""

from __future__ import annotations

from datetime import date

from .conftest import run

MASSAGE = "trt_massaggio_relax_90"
SPA = "trt_ingresso_90"


def _setup(coordinator):
    maria, giulia = coordinator.operators[:2]
    maria["phone"] = "347 1110001"
    giulia["phone"] = "347 1110002"
    coordinator._data["settings"].update({"op_day_enabled": True, "op_day_time": "08:00", "op_day_when": "same"})
    return maria, giulia


def _book(coordinator, op, hour, name="Anna", notes="", treatment=MASSAGE):
    rows = [{"treatment_id": treatment, "entries": [{
        "start": f"2026-12-07T{hour}:00:00", "first_name": name, "last_name": "Rossi", "phone": f"347 99900{hour}",
        "operator_ids": [op["id"]] if treatment == MASSAGE else [], "operator_notes": notes,
        # 3.29.0: the reception's note never reaches her.
        "notes": "riservata reception"}]}]
    booked = run(coordinator.async_create_bookings(rows))["appointments"][0]
    stored = next(a for a in coordinator.appointments if a["id"] == booked["id"])
    stored["offer_state"] = ""  # she accepted the offer
    stored["operator_id"] = op["id"] if treatment == MASSAGE else stored.get("operator_id")
    return booked


def test_sends_her_massages_once_at_the_time(coordinator, sent, freeze) -> None:
    freeze("2026-12-06 10:00")
    maria, giulia = _setup(coordinator)
    _book(coordinator, maria, "15", name="Sara")
    _book(coordinator, maria, "10", notes="preferisce pressione leggera")
    _book(coordinator, maria, "12", treatment=SPA)
    sent.clear()
    freeze("2026-12-07 07:59")
    assert run(coordinator.async_operator_day_tick())["sent"] is False
    freeze("2026-12-07 08:01")
    result = run(coordinator.async_operator_day_tick())
    assert result["sent"] and result["day"] == "2026-12-07"
    assert len(sent) == 1  # Giulia has nothing: no message
    text = sent[0]["message"]
    assert text.startswith(f"Buongiorno {maria['name'].split()[0]}")
    assert "massaggi di oggi, lunedì 7 dicembre" in text
    assert text.index("10:00–11:30") < text.index("15:00–16:30")
    assert "Anna Rossi" in text and "📝 preferisce pressione leggera" in text
    assert "riservata reception" not in text
    assert "Ingresso" not in text  # massages only
    assert "Totale: 2 massaggi · 3 ore" in text
    # Once a day, even if the scheduler runs again or Home Assistant restarts.
    run(coordinator.async_operator_day_tick())
    assert len(sent) == 1


def test_evening_before_and_skip(coordinator, sent, freeze) -> None:
    freeze("2026-12-06 10:00")
    maria, giulia = _setup(coordinator)
    coordinator._data["settings"].update({"op_day_when": "eve", "op_day_time": "20:00", "op_day_skip": [giulia["id"]]})
    _book(coordinator, maria, "10")
    _book(coordinator, giulia, "11")
    sent.clear()
    freeze("2026-12-06 20:05")
    run(coordinator.async_operator_day_tick())
    assert len(sent) == 1 and "massaggi di domani" in sent[0]["message"]
    preview = {p["name"]: p for p in coordinator.operator_day_preview(date(2026, 12, 7))}
    assert preview[giulia["name"]]["skip"] and preview[giulia["name"]]["count"] == 1


def test_off_and_cancelled(coordinator, sent, freeze) -> None:
    freeze("2026-12-06 10:00")
    maria, _ = _setup(coordinator)
    booked = _book(coordinator, maria, "10")
    coordinator._data["settings"]["op_day_enabled"] = False
    freeze("2026-12-07 09:00")
    assert run(coordinator.async_operator_day_tick())["sent"] is False
    next(a for a in coordinator.appointments if a["id"] == booked["id"])["status"] = "cancelled"
    assert run(coordinator.async_send_operator_day(date(2026, 12, 7)))["sent"] == 0


def test_test_goes_to_one_phone(coordinator, sent, freeze) -> None:
    freeze("2026-12-06 10:00")
    maria, _ = _setup(coordinator)
    _book(coordinator, maria, "10")
    sent.clear()
    result = run(coordinator.async_send_operator_day(date(2026, 12, 7), test_phone="333 0000000"))
    assert result["sent"] == 1 and sent[0]["message"].startswith("[PROVA per")
    assert sent[0]["chat_id"].startswith("39333")

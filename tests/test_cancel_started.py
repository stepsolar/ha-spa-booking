"""3.37.0: cancelling a massage already begun or done."""

from __future__ import annotations

from custom_components.spa_booking import services

from .conftest import run

MASSAGE_90 = "trt_massaggio_relax_90"


def _massage(coordinator, start="2026-11-16 15:00"):
    maria = coordinator.operators[0]["id"]
    booked = run(coordinator.async_create_appointment(
        treatment_id=MASSAGE_90, start=start, first_name="Anna", last_name="Rossi",
        phone="347 1234567", operator_ids=[maria]))
    stored = next(a for a in coordinator.appointments if a["id"] == booked["id"])
    stored["status"] = "confirmed"
    return stored


def _count(coordinator, month="2026-11"):
    return coordinator.monthly_report(month)["total"]


def test_started_massage_still_counted_after_cancel_and_delete(coordinator, freeze, sent) -> None:
    freeze("2026-11-16 09:00")
    appointment = _massage(coordinator)
    freeze("2026-11-16 15:30")
    sent.clear()
    run(coordinator.async_cancel_appointment(appointment["id"], notify_operators=False, count_for_operator=True))
    assert appointment["cancelled_started"] and appointment["counted_for_operator"]
    assert not sent  # nobody told
    assert _count(coordinator) == 1
    run(coordinator.async_delete_appointment(appointment["id"]))
    assert _count(coordinator) == 1
    assert coordinator._data["operator_work"][0]["operator_id"] == appointment["operator_id"]


def test_started_massage_not_counted(coordinator, freeze, sent) -> None:
    freeze("2026-11-16 09:00")
    appointment = _massage(coordinator)
    freeze("2026-11-16 15:30")
    run(coordinator.async_cancel_appointment(appointment["id"], notify_operators=False, count_for_operator=False))
    assert not appointment["counted_for_operator"]
    assert _count(coordinator) == 0
    run(coordinator.async_delete_appointment(appointment["id"]))
    assert _count(coordinator) == 0


def test_future_massage_never_counted(coordinator, freeze, sent) -> None:
    freeze("2026-11-14 09:00")
    appointment = _massage(coordinator)
    run(coordinator.async_cancel_appointment(appointment["id"], count_for_operator=True))
    assert not appointment["cancelled_started"] and not appointment["counted_for_operator"]
    assert _count(coordinator) == 0


def test_schema_has_the_new_choices() -> None:
    data = services.CANCEL_APPOINTMENT_SCHEMA({"appointment_id": "x"})
    assert data["notify_operators"] is True and data["count_for_operator"] is False

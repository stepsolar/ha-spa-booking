"""3.41.0: the cancellation sent (again) from a cancelled appointment."""

from __future__ import annotations

import pytest

from custom_components.spa_booking.exceptions import ValidationError

from .conftest import run

MASSAGE_90 = "trt_massaggio_relax_90"


def _group(coordinator):
    ops = [o["id"] for o in coordinator.operators]
    entries = [{"start": "2026-11-16T15:00:00", "first_name": "Anna", "last_name": "Rossi", "phone": "347 1234567",
                "person": i, "operator_id": ops[i % len(ops)]} for i in range(2)]
    return run(coordinator.async_create_bookings([{"treatment_id": MASSAGE_90, "entries": entries}]))["appointments"]


def test_only_a_cancelled_appointment(coordinator, freeze) -> None:
    freeze("2026-11-14 09:00")
    first, _ = _group(coordinator)
    with pytest.raises(ValidationError):
        run(coordinator.async_send_cancellation(first["id"]))


def test_guest_and_masseuses_for_the_whole_booking(coordinator, freeze, sent) -> None:
    freeze("2026-11-14 09:00")
    first, second = _group(coordinator)
    run(coordinator.async_cancel_appointment(first["id"], whole_group=True, notify_operators=False))
    sent.clear()
    result = run(coordinator.async_send_cancellation(first["id"], whole_group=True, reason="maltempo"))
    assert sorted(result["appointment_ids"]) == sorted([first["id"], second["id"]])
    assert result["guest"]["sent"] == 1 and result["operators"] == 2
    assert any("maltempo" in m["message"] for m in sent)
    for aid in (first["id"], second["id"]):
        stored = next(a for a in coordinator.appointments if a["id"] == aid)
        assert stored["cancel_notice_guest_at"] and stored["cancel_notice_operators_at"]
        assert stored["cancel_reason"] == "maltempo"


def test_nobody_chosen(coordinator, freeze) -> None:
    freeze("2026-11-14 09:00")
    first, _ = _group(coordinator)
    run(coordinator.async_cancel_appointment(first["id"]))
    with pytest.raises(ValidationError):
        run(coordinator.async_send_cancellation(first["id"], notify_guest=False, notify_operators=False))

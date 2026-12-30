"""3.39.1: an appointment id is never shared by two appointments."""

from __future__ import annotations

import copy

from .conftest import run

MASSAGE_90 = "trt_massaggio_relax_90"


def _group(coordinator):
    ops = [o["id"] for o in coordinator.operators]
    entries = [{"start": "2026-11-16T15:00:00", "first_name": "Monica", "last_name": "Pavan", "phone": "347 1234567",
                "person": i, "operator_id": ops[i % len(ops)]} for i in range(2)]
    return run(coordinator.async_create_bookings([{"treatment_id": MASSAGE_90, "entries": entries}]))["appointments"]


def test_batch_rows_with_the_same_id_get_their_own(coordinator, freeze) -> None:
    freeze("2026-11-14 09:00")
    first, second = _group(coordinator)
    ops = [o["id"] for o in coordinator.operators]
    rows = [{"appointment_id": first["id"], "treatment_id": MASSAGE_90, "start": "2026-11-16 15:00", "person": i,
             "operator_id": ops[i % len(ops)]} for i in range(2)]
    run(coordinator.async_update_booking_batch(first["id"], rows))
    live = [a for a in coordinator.appointments if a["status"] != "cancelled"]
    ids = [a["id"] for a in coordinator.appointments]
    assert len(ids) == len(set(ids))
    assert len(live) == 2 and first["id"] in {a["id"] for a in live}


def test_stored_duplicates_are_repaired_on_load(coordinator, freeze) -> None:
    freeze("2026-11-14 09:00")
    first, second = _group(coordinator)
    raw = copy.deepcopy(coordinator._data)
    for appointment in raw["appointments"]:
        appointment["id"] = first["id"]
    data, stale = coordinator._upgrade(raw)
    ids = [a["id"] for a in data["appointments"]]
    assert stale and len(ids) == len(set(ids)) and ids[0] == first["id"]
    assert data["appointments"][1]["history"][-1]["changes"][0]["old"] == first["id"]

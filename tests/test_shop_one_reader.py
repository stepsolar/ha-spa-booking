"""3.30.0: one Spa Booking reads the shop; the copies two readers made go."""

from __future__ import annotations

import copy

from .conftest import run
from .test_wp_shop import _item, shop  # noqa: F401 - the fixture


class _Engine:
    active = True

    def __init__(self, sender: bool, peer_new: bool = True) -> None:
        self.sender = sender
        self.peer_new = peer_new

    def is_sender(self) -> bool:
        return self.sender

    def peer_at_least(self, version: str) -> bool:
        return self.peer_new

    def note_local(self) -> int:
        return 0


def _wp(coordinator):
    return [v for v in coordinator.vouchers if v.get("source") == "wordpress"]


def test_only_the_sender_reads_the_shop(coordinator, shop) -> None:  # noqa: F811
    coordinator.sync = _Engine(sender=False)
    result = run(coordinator.async_wp_sync())
    assert "altro Spa Booking" in result["skipped"] and not _wp(coordinator)
    assert "altro Spa Booking" in run(coordinator.async_wp_tick())["skipped"]
    coordinator.sync = _Engine(sender=True)
    assert run(coordinator.async_wp_sync())["added"] == 1


def _twin(coordinator, first, appointment_id):
    """The copy the other Spa Booking made: own cards, own points."""
    twins = {}
    for role, new_id in (("buyer_client_id", "cli_twin_b"), ("recipient_client_id", "cli_twin_r")):
        original = next(c for c in coordinator.clients if c["id"] == first[role])
        twin = copy.deepcopy(original)
        twin["id"] = new_id
        twin["loyalty_log"] = ([{"at": "2026-11-13T09:00:01+00:00", "kind": "voucher", "points": 8,
                                 "note": "Acquisto voucher", "code": "", "by": "Shop online"}]
                               if role == "buyer_client_id" else [])
        coordinator.clients.append(twin)
        twins[role] = new_id
    copy_voucher = copy.deepcopy(first)
    copy_voucher.update(id="vou_zzzz", points_at="2026-11-13T09:00:01+00:00", appointment_ids=[appointment_id],
                        status="redeemed", **twins)
    coordinator.vouchers.append(copy_voucher)
    return copy_voucher


def test_two_copies_become_one(coordinator, shop, sent) -> None:  # noqa: F811
    run(coordinator.async_update_settings(loyalty_enabled=True))
    run(coordinator.async_wp_sync())
    first = _wp(coordinator)[0]
    buyer_id = first["buyer_client_id"]
    assert buyer_id and first["recipient_client_id"]
    booked = run(coordinator.async_create_appointment(
        treatment_id="trt_ingresso_90", start="2026-11-14T10:00:00+01:00", first_name="Filippo", phone="333 9999999"))
    appointment = next(a for a in coordinator.appointments if a["id"] == booked["id"])
    _twin(coordinator, first, appointment["id"])
    appointment["client_id"] = "cli_twin_b"
    assert len(_wp(coordinator)) == 2

    # While the other Spa Booking is older, nothing is merged.
    coordinator.sync = _Engine(sender=True, peer_new=False)
    run(coordinator.async_wp_sync())
    assert len(_wp(coordinator)) == 2

    coordinator.sync = _Engine(sender=True)
    run(coordinator.async_wp_sync())
    left = _wp(coordinator)
    assert len(left) == 1 and left[0]["id"] == "vou_zzzz" and left[0]["appointment_ids"] == [appointment["id"]]
    ids = {c["id"] for c in coordinator.clients}
    # The other copy's cards folded into the kept ones, its points gone.
    assert buyer_id not in ids and "cli_twin_b" in ids and "cli_twin_r" in ids
    buyer = next(c for c in coordinator.clients if c["id"] == "cli_twin_b")
    assert [e["kind"] for e in buyer["loyalty_log"]].count("voucher") == 1
    assert appointment["client_id"] == "cli_twin_b"
    assert "1 doppioni uniti" in coordinator._data["settings"]["wp_last_result"]
    # Again: nothing more to merge.
    run(coordinator.async_wp_sync())
    assert len(_wp(coordinator)) == 1 and "doppioni" not in coordinator._data["settings"]["wp_last_result"]


def test_no_phone_same_name_and_email_is_one_card(coordinator, shop) -> None:  # noqa: F811
    shop["items"] = [_item("A-1", buyer_phone="", order_id=1), _item("B-2", buyer_phone="", order_id=2)]
    run(coordinator.async_wp_sync())
    buyers = {v["buyer_client_id"] for v in _wp(coordinator)}
    assert len(buyers) == 1
    recipients = {v["recipient_client_id"] for v in _wp(coordinator)}
    assert len(recipients) == 1
    names = [c for c in coordinator.clients if c.get("first_name") == "Filippo"]
    assert len(names) == 1

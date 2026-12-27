"""3.34.0: subscriptions («abbonamenti»): personal, entries used at the entrance."""

from __future__ import annotations

import pytest

from custom_components.spa_booking import services
from custom_components.spa_booking.exceptions import ValidationError

from .conftest import run

SPA = "trt_ingresso_90"
MASSAGE = "trt_massaggio_relax_90"


def _sell(coordinator, couple=False, items=None, **extra):
    holders = [{"name": "Anna Rossi", "phone": "347 1234567"}]
    if couple:
        holders.append({"name": "Marco Bianchi", "phone": ""})
    return run(coordinator.async_create_subscription(
        holders, items or [{"treatment_id": SPA, "total": 10}], couple=couple, months=12, price=300,
        created_by_name="Reception", **extra))["subscription"]


def _book(coordinator, people=1, phone="347 1234567", treatment=SPA, start="2026-11-16T15:00:00"):
    entries = [{"start": start, "first_name": "Anna", "last_name": "Rossi", "phone": phone, "person": i}
               for i in range(people)]
    return run(coordinator.async_create_bookings([{"treatment_id": treatment, "entries": entries}]))["appointments"]


def _stored(coordinator, aid):
    return next(a for a in coordinator.appointments if a["id"] == aid)


def test_sold_and_sent(coordinator, sent, freeze) -> None:
    freeze("2026-11-14 09:00")
    sub = _sell(coordinator, items=[{"treatment_id": SPA, "total": 10}, {"treatment_id": MASSAGE, "total": 5}])
    assert sub["code"].startswith("ABB-") and sub["expires_on"] == "2027-11-14"
    assert [i["left"] for i in sub["items"]] == [10, 5]
    assert sent and "restano 10 su 10" in sent[-1]["message"] and "non cedibile" in sent[-1]["message"]


def test_entry_used_at_the_entrance_and_the_client_told(coordinator, sent, freeze) -> None:
    freeze("2026-11-16 14:00")
    sub = _sell(coordinator)
    aid = _book(coordinator)[0]["id"]
    run(coordinator.async_link_subscription(aid, sub["id"]))
    assert _stored(coordinator, aid)["price"] == 0
    assert coordinator._payment_totals(_stored(coordinator, aid))["due"] == 0
    stored = _stored(coordinator, aid)
    stored["status"] = "confirmed"
    sent.clear()
    run(coordinator.async_check_in_appointment(aid))
    current = coordinator.subscription_payload(coordinator._subscription(sub["id"]))
    assert current["items"][0]["left"] == 9
    assert any("restano 9 su 10" in m["message"] for m in sent)
    # Undoing the entrance gives it back.
    run(coordinator.async_check_in_appointment(aid, False))
    assert coordinator.subscription_left(coordinator._subscription(sub["id"]))[SPA] == 10


def test_personal_not_for_somebody_else(coordinator, freeze) -> None:
    freeze("2026-11-14 09:00")
    sub = _sell(coordinator)
    aid = _book(coordinator, phone="333 9999999")[0]["id"]
    with pytest.raises(ValidationError, match="personale"):
        run(coordinator.async_link_subscription(aid, sub["id"]))
    assert coordinator.subscriptions_for(aid) == []


def test_couple_one_entry_for_both(coordinator, sent, freeze) -> None:
    freeze("2026-11-16 14:00")
    sub = _sell(coordinator, couple=True)
    group = _book(coordinator, people=2)
    run(coordinator.async_link_subscription(group[0]["id"], sub["id"]))
    assert all(_stored(coordinator, a["id"])["subscription_id"] == sub["id"] for a in group)
    for a in group:
        _stored(coordinator, a["id"])["status"] = "confirmed"
        run(coordinator.async_check_in_appointment(a["id"]))
    assert coordinator.subscription_left(coordinator._subscription(sub["id"]))[SPA] == 9


def test_couple_needs_both_names(coordinator, freeze) -> None:
    freeze("2026-11-14 09:00")
    with pytest.raises(ValidationError, match="coppia"):
        run(coordinator.async_create_subscription(
            [{"name": "Anna", "phone": "347 1234567"}], [{"treatment_id": SPA, "total": 10}], couple=True,
            created_by_name="Reception"))


def test_absent_without_notice_uses_the_entry(coordinator, sent, freeze) -> None:
    freeze("2026-11-16 18:00")
    sub = _sell(coordinator)
    aid = _book(coordinator)[0]["id"]
    run(coordinator.async_link_subscription(aid, sub["id"]))
    _stored(coordinator, aid)["status"] = "confirmed"
    sent.clear()
    run(coordinator.async_subscription_absent(aid, by="Reception"))
    assert coordinator.subscription_left(coordinator._subscription(sub["id"]))[SPA] == 9
    assert "non era stato disdetto" in sent[-1]["message"]
    with pytest.raises(ValidationError):
        run(coordinator.async_subscription_absent(aid))


def test_manual_use_undo_and_finished(coordinator, sent, freeze) -> None:
    freeze("2026-11-14 09:00")
    sub = _sell(coordinator, items=[{"treatment_id": SPA, "total": 2}])
    first = run(coordinator.async_subscription_use(sub["id"], [SPA], by="Reception"))
    assert "ultimo ingresso" in sent[-1]["message"]
    run(coordinator.async_subscription_use(sub["id"], [SPA]))
    assert "tutti gli ingressi" in sent[-1]["message"]
    assert coordinator.subscription_state(coordinator._subscription(sub["id"])) == "esaurito"
    with pytest.raises(ValidationError):
        run(coordinator.async_subscription_use(sub["id"], [SPA]))
    run(coordinator.async_subscription_undo(sub["id"], first["use"]["id"]))
    assert coordinator.subscription_left(coordinator._subscription(sub["id"]))[SPA] == 1


def test_unlink_gives_the_price_back(coordinator, freeze) -> None:
    freeze("2026-11-14 09:00")
    sub = _sell(coordinator)
    aid = _book(coordinator)[0]["id"]
    before = _stored(coordinator, aid)["price"]
    run(coordinator.async_link_subscription(aid, sub["id"]))
    run(coordinator.async_link_subscription(aid, ""))
    assert _stored(coordinator, aid)["subscription_id"] == "" and _stored(coordinator, aid)["price"] == before


def test_expiry_reminder_once(coordinator, sent, freeze) -> None:
    freeze("2026-11-14 09:00")
    sub = _sell(coordinator, send=False)
    freeze("2027-10-20 10:00")
    assert run(coordinator.async_subscription_expiry_tick())["sent"] == 1
    assert "scade il 14/11/2027" in sent[-1]["message"]
    assert run(coordinator.async_subscription_expiry_tick())["sent"] == 0
    assert sub["id"]


def test_reception_sells_admin_deletes() -> None:
    assert services.SERVICE_LEVELS["create_subscription"] == "operator"
    assert services.SERVICE_LEVELS["subscription_use"] == "operator"
    assert services.SERVICE_LEVELS["delete_subscription"] == "admin"

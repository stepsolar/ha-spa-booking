"""3.24.2: a person's accessory is paid once per booking; one-person packages made here are in the menu."""

from __future__ import annotations

from .conftest import run

SPA = "trt_ingresso_90"
MASSAGE = "trt_massaggio_relax_90"


def _party(coordinator, extra):
    """PZ95Q: three people, each spa + massage, each with a drink."""
    ops = [o["id"] for o in coordinator.operators]
    rows = [
        {"treatment_id": SPA, "entries": [
            {"start": "2026-11-14T10:00:00", "first_name": "Anna", "phone": "347 1234567", "person": p,
             "extras": [extra], "price": 40} for p in range(3)]},
        {"treatment_id": MASSAGE, "entries": [
            {"start": f"2026-11-14T{h}:00:00", "first_name": "Anna", "phone": "347 1234567", "person": p,
             "operator_ids": ops, "extras": [extra], "price": 60} for p, h in ((0, "12"), (1, "14"), (2, "16"))]},
    ]
    booked = run(coordinator.async_create_bookings(rows))["appointments"]
    return [next(a for a in coordinator.appointments if a["id"] == b["id"]) for b in booked]


def test_drink_paid_once_per_person(coordinator, freeze) -> None:
    freeze("2026-11-13 10:00")
    drink = coordinator.accessories[0]
    drink["price"] = 10.0
    live = _party(coordinator, drink["id"])
    total = round(sum(coordinator._payment_totals(a)["total"] for a in live), 2)
    assert total == 3 * (40 + 60) + 3 * 10  # 330, not 360
    # The guest reads the drink once per person, on the treatment that pays it.
    text = "\n".join(coordinator._appointment_lines([coordinator.appointment_payload(a) for a in live], with_price=True))
    assert text.count(drink["label"]) == 3
    # If the first treatment is cancelled, the next one pays the drink.
    first = min((a for a in live if (a.get("person") or 0) == 0), key=lambda a: a["start"])
    first["status"] = "cancelled"
    second = next(a for a in live if (a.get("person") or 0) == 0 and a is not first)
    assert coordinator._payment_totals(second)["total"] == 70


def test_one_person_package_made_here_is_in_the_menu(coordinator) -> None:
    run(coordinator.async_update_settings(
        packages=[{"id": "pkg_relax", "name": "Relax SPA - Relax 60' - Drink", "people": 1,
                   "treatment_ids": [SPA, MASSAGE], "price": 110}],
        wp_products=[{"product_id": 9, "variation_id": 0, "name": "Ingresso singolo", "price": 30}],
        wp_product_map={"9:0": {"people": 1, "treatment_ids": [SPA]}}))
    menu = [p["key"] for p in coordinator.shop_packages(menu=True)]
    assert "pkg_relax" in menu and "9:0" not in menu  # a shop voucher for one stays out
    assert {"pkg_relax", "9:0"} <= {p["key"] for p in coordinator.shop_packages()}

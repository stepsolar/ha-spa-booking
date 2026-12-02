"""3.24.0: accessories in the guest's confirmation; per-operator monthly summary."""

from __future__ import annotations

from .conftest import run

MASSAGE = "trt_massaggio_relax_90"


def _book(coordinator, extras):
    ops = [o["id"] for o in coordinator.operators]
    rows = [{"treatment_id": MASSAGE, "entries": [{
        "start": "2026-11-14T10:00:00", "first_name": "Anna", "phone": "347 1234567",
        "operator_ids": ops, "extras": extras}]}]
    booked = run(coordinator.async_create_bookings(rows))["appointments"]
    return coordinator.appointment_payload(next(a for a in coordinator.appointments if a["id"] == booked[0]["id"]))


def test_confirmation_names_the_accessories(coordinator, freeze) -> None:
    freeze("2026-11-13 10:00")
    accessory = coordinator.accessories[0]
    accessory["price"] = 5.0
    payload = _book(coordinator, [accessory["id"]])
    text = coordinator.format_summary_group([payload])
    assert f"· con {accessory['label']} 5,00 €" in text
    # A text of the reception's own can name them where it likes.
    coordinator._data["settings"]["summary_message"] = "Accessori: {accessori}"
    assert coordinator.format_summary_group([payload]) == f"Accessori: {accessory['label']}"


def test_confirmation_without_accessories_is_unchanged(coordinator, freeze) -> None:
    freeze("2026-11-13 10:00")
    payload = _book(coordinator, [])
    assert "· con " not in coordinator.format_summary_group([payload])


def test_operator_can_be_left_out_of_the_monthly_summary(coordinator, sent, freeze) -> None:
    freeze("2026-11-13 10:00")
    payload = _book(coordinator, [])
    appointment = next(a for a in coordinator.appointments if a["id"] == payload["id"])
    appointment["status"] = "confirmed"
    operator = coordinator._operator(appointment["operator_id"])
    operator["phone"] = "347 7654321"
    coordinator._data["settings"]["report_per_operator"] = True
    run(coordinator.async_send_monthly_report("2026-11"))
    personal = [m for m in sent if "RIEPILOGO PERSONALE" in str(m.get("message"))]
    assert personal
    sent.clear()
    updated = run(coordinator.async_update_operator(operator["id"], report_monthly=False))
    assert updated["report_monthly"] is False
    run(coordinator.async_send_monthly_report("2026-11"))
    assert not [m for m in sent if "RIEPILOGO PERSONALE" in str(m.get("message"))]


def test_local_package_books_like_a_shop_one(coordinator, freeze) -> None:
    """3.24.0: a package made in Configurazione › Pacchetti, with category and tag."""
    freeze("2026-11-13 10:00")
    next(t for t in coordinator.treatments if t["id"] == MASSAGE)["price"] = 80.0
    accessory = coordinator.accessories[0]
    accessory["price"] = 5.0
    run(coordinator.async_update_settings(
        package_categories=[{"id": "pcat_coppia", "name": "Coppia", "color": "#c0a"}],
        package_tags=[{"id": "ptag_natale", "name": "Natale"}],
        packages=[{"id": "pkg_dolce", "name": "Dolce coppia", "people": 2, "treatment_ids": [MASSAGE],
                   "extras": [accessory["id"]], "price": 130, "category_id": "pcat_coppia",
                   "tag_ids": ["ptag_natale"]},
                  {"name": "Spento", "people": 2, "treatment_ids": [MASSAGE], "price": 10, "active": False}]))
    packages = coordinator.shop_packages(min_people=2)
    assert [p["name"] for p in packages] == ["Dolce coppia"]
    package = packages[0]
    assert package["source"] == "local" and package["category_id"] == "pcat_coppia" and package["tag_ids"] == ["ptag_natale"]
    ops = [o["id"] for o in coordinator.operators]
    rows = [{"treatment_id": MASSAGE, "entries": [
        {"start": f"2026-11-14T{h}:00:00", "first_name": "Anna", "phone": "347 1234567", "person": p,
         "operator_ids": ops, "extras": [accessory["id"]], "package_key": "pkg_dolce", "package_group": "g"}
        for p, h in ((0, "10"), (1, "12"))]}]
    booked = run(coordinator.async_create_bookings(rows))["appointments"]
    live = [next(a for a in coordinator.appointments if a["id"] == b["id"]) for b in booked]
    assert all(a["package_name"] == "Dolce coppia" for a in live)
    # The accessory is in the package: the guests pay the package price only.
    assert round(sum(coordinator._payment_totals(a)["total"] for a in live), 2) == 130.0
    text = "\n".join(coordinator._appointment_lines([coordinator.appointment_payload(a) for a in live], with_price=True))
    assert "📦 *Dolce coppia* · 130,00 €" in text and f"inclusi: {accessory['label']}" in text

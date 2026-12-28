"""3.36.0: agencies with logo and commission, named on the bookings."""

from __future__ import annotations

import pytest

from custom_components.spa_booking import services
from custom_components.spa_booking.exceptions import ValidationError

from .conftest import run

SPA = "trt_ingresso_90"
LOGO = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="


def test_save_update_and_logo(coordinator) -> None:
    agency = run(coordinator.async_save_agency({"name": "Sicilia Travel", "commission_pct": "10,5", "logo": LOGO,
                                                "email": "Info@SiciliaTravel.it"}))["agency"]
    assert agency["commission_pct"] == 10.5 and agency["logo"] == LOGO and agency["email"] == "info@siciliatravel.it"
    run(coordinator.async_save_agency({"id": agency["id"], "name": "Sicilia Travel", "city": "Agrigento"}))
    stored = coordinator.agencies[0]
    assert stored["city"] == "Agrigento" and stored["logo"] == LOGO
    with pytest.raises(ValidationError):
        run(coordinator.async_save_agency({"name": "Altra", "logo": "javascript:alert(1)"}))
    with pytest.raises(ValidationError):
        run(coordinator.async_save_agency({"name": "Altra", "commission_pct": 150}))
    with pytest.raises(ValidationError, match="già"):
        run(coordinator.async_save_agency({"name": "sicilia travel", "city": "agrigento"}))


def test_import_from_the_model(coordinator) -> None:
    run(coordinator.async_save_agency({"name": "Sicilia Travel", "city": "Agrigento"}))
    rows = [
        {"name": "Sicilia Travel", "city": "Agrigento", "phone": "0922 123456", "commission_pct": "10"},
        {"name": "Viaggi del Sole", "city": "Palermo", "email": "p@viaggidelsole.it", "commission_pct": "8%"},
        {"name": "Sbagliata", "commission_pct": "200"},
        {"name": ""},
    ]
    result = run(coordinator.async_import_agencies(rows))
    assert (result["added"], result["updated"], result["skipped"]) == (1, 1, 2)
    first = next(a for a in coordinator.agencies if a["name"] == "Sicilia Travel")
    assert first["phone"] == "0922 123456" and first["commission_pct"] == 10
    assert next(a for a in coordinator.agencies if a["name"] == "Viaggi del Sole")["commission_pct"] == 8
    assert result["errors"]


def test_booking_with_agency_and_delete(coordinator, freeze) -> None:
    freeze("2026-11-14 09:00")
    agency = run(coordinator.async_save_agency({"name": "Sicilia Travel"}))["agency"]
    entries = [{"start": "2026-11-16T15:00:00", "first_name": "Anna", "last_name": "Rossi", "phone": "347 1234567",
                "person": i} for i in range(2)]
    made = run(coordinator.async_create_bookings([{"treatment_id": SPA, "entries": entries, "agency_id": agency["id"]}]))
    ids = [a["id"] for a in made["appointments"]]
    assert all(next(a for a in coordinator.appointments if a["id"] == i)["agency_id"] == agency["id"] for i in ids)
    run(coordinator.async_set_appointment_agency(ids[0], ""))
    assert all(not next(a for a in coordinator.appointments if a["id"] == i)["agency_id"] for i in ids)
    run(coordinator.async_set_appointment_agency(ids[0], agency["id"]))
    run(coordinator.async_delete_agency(agency["id"]))
    assert not coordinator.agencies
    assert all(not next(a for a in coordinator.appointments if a["id"] == i)["agency_id"] for i in ids)


def test_levels() -> None:
    assert services.SERVICE_LEVELS["save_agency"] == "operator"
    assert services.SERVICE_LEVELS["import_agencies"] == "manager"
    assert services.SERVICE_LEVELS["delete_agency"] == "manager"

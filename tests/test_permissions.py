"""Server-side access levels: the card's Accessi tab is enforced by services."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.spa_booking import services
from custom_components.spa_booking.const import DOMAIN, KEY_PERMISSIONS, KEY_SETTINGS
from custom_components.spa_booking.exceptions import ValidationError

from .conftest import run

def _user(uid, name, admin=False):
    return SimpleNamespace(
        id=uid, name=name, is_admin=admin, is_owner=False, is_active=True,
        system_generated=False, credentials=[],
    )


USERS = {
    "u_admin_ha": _user("u_admin_ha", "Stefano", admin=True),
    "u_operator": _user("u_operator", "Laura"),
    "u_reader": _user("u_reader", "Ospite"),
    "u_stranger": _user("u_stranger", "Estraneo"),
    "u_giulia": _user("u_giulia", "Giulia"),
    "u_tablet": _user("u_tablet", "Tablet reception"),
}


@pytest.fixture
def setup(coordinator):
    coordinator._data[KEY_SETTINGS][KEY_PERMISSIONS] = {
        "u_operator": "operator",
        "u_reader": "read",
        "u_giulia": "therapist",
    }
    coordinator._data[KEY_SETTINGS]["wp_secret"] = "segreto"
    coordinator._data[KEY_SETTINGS]["web_token"] = "token-sito"
    hass = MagicMock()
    hass.data = {DOMAIN: coordinator}
    hass.async_add_executor_job = coordinator.hass.async_add_executor_job
    hass.auth.async_get_user = AsyncMock(side_effect=lambda uid: USERS.get(uid))
    return hass, coordinator


def _call(hass, user_id, data=None):
    return SimpleNamespace(
        hass=hass,
        data=data or {},
        context=SimpleNamespace(user_id=user_id),
    )


@pytest.mark.parametrize(
    ("user_id", "expected"),
    [
        (None, "admin"),  # automations and scripts act as the system
        ("u_admin_ha", "admin"),
        ("u_operator", "operator"),
        ("u_reader", "read"),
        ("u_stranger", "none"),  # same rule as the card: not listed = no access
    ],
)
def test_caller_level(setup, user_id, expected) -> None:
    hass, coordinator = setup
    assert run(services.caller_level(_call(hass, user_id), coordinator)) == expected


def test_reader_cannot_book(setup) -> None:
    hass, _ = setup
    handler = services._guarded(services.SERVICE_CREATE_APPOINTMENT, AsyncMock())
    with pytest.raises(ValidationError):
        run(handler(_call(hass, "u_reader")))


def test_operator_can_book_but_not_configure(setup) -> None:
    hass, _ = setup
    inner = AsyncMock(return_value={"ok": True})
    assert run(services._guarded(services.SERVICE_CREATE_APPOINTMENT, inner)(_call(hass, "u_operator"))) == {"ok": True}
    with pytest.raises(ValidationError):
        run(services._guarded(services.SERVICE_ADD_TREATMENT, inner)(_call(hass, "u_operator")))
    with pytest.raises(ValidationError):
        run(services._guarded(services.SERVICE_SEND_PROMO, inner)(_call(hass, "u_operator")))


def test_unlisted_services_default_to_admin(setup) -> None:
    hass, _ = setup
    handler = services._guarded("some_future_service", AsyncMock())
    with pytest.raises(ValidationError):
        run(handler(_call(hass, "u_operator")))
    run(handler(_call(hass, "u_admin_ha")))


def test_secrets_hidden_from_non_admin(setup) -> None:
    hass, _ = setup
    data = run(services._async_export_data(_call(hass, "u_operator")))["data"]
    assert data["settings"]["wp_secret"] == ""
    assert data["settings"]["web_token"] == ""
    config = run(services._async_get_config(_call(hass, "u_reader")))["config"]
    assert config["settings"]["wp_secret"] == ""
    admin = run(services._async_export_data(_call(hass, "u_admin_ha")))["data"]
    assert admin["settings"]["wp_secret"] == "segreto"


def test_operator_may_only_change_layout(setup) -> None:
    hass, coordinator = setup
    run(services._async_update_settings(_call(hass, "u_operator", {"appearance": "dark"})))
    assert coordinator._data[KEY_SETTINGS]["appearance"] == "dark"
    with pytest.raises(ValidationError):
        run(services._async_update_settings(_call(hass, "u_operator", {"web_public_url": "http://evil"})))
    assert coordinator._data[KEY_SETTINGS].get("web_public_url", "") == ""


def test_every_service_has_a_level() -> None:
    for service in services.ALL_SERVICES:
        level = services.SERVICE_LEVELS.get(service, "admin")
        assert level in services._LEVEL_RANK


def test_every_notification_setting_the_card_saves_is_accepted() -> None:
    """2.3.7: «Salva» in Notifiche sent keys the service schema refused."""
    import re
    from pathlib import Path

    card = Path(__file__).parents[1] / "custom_components/spa_booking/frontend/spa-booking-card.js"
    text = card.read_text(encoding="utf-8")
    block = re.search(r"const NOTIFY_SAVE_KEYS = \[(.*?)\];", text, re.S).group(1)
    keys = re.findall(r'"([a-z_]+)"', block) + ["deposit_test_phone", "summary_test_phone", "review_request_test_phone"]
    accepted = {str(key) for key in services.UPDATE_SETTINGS_SCHEMA.schema}
    assert not [key for key in keys if key not in accepted]
    payload = {key: "x" for key in keys}
    payload.update({
        "appointment_reminder_auto": True, "appointment_reminder_hours": 12, "review_request_auto": True,
        "review_request_after_hours": 6, "offer_timeout_hours": 24, "offer_reminder_hours": 2, "report_per_operator": True,
        "low_spa_alert": True, "low_spa_min": 3, "low_spa_hours": 24, "low_spa_category_ids": ["spa"],
        "low_spa_move": "propose", "low_spa_move_days": 3, "low_spa_move_reply": True,
        "op_day_enabled": True, "op_day_when": "eve", "op_day_notes": True, "op_day_spa": False, "op_day_skip": ["op_1"],
        "request_reminder_enabled": True, "request_reminder_first_min": 30, "request_reminder_every_hours": 24,
        "request_deadline_hours": 24, "request_reminder_last_hours": 3,
        "subscription_expiry_days": 30, "subscription_notify": True, "subscription_discount_1y": 20, "subscription_discount_2y": 10,
    })
    services.UPDATE_SETTINGS_SCHEMA(payload)

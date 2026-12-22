"""3.31.1: a loyalty voucher marked used by mistake goes back; send it now."""

from __future__ import annotations

import pytest

from custom_components.spa_booking.exceptions import ValidationError

from .conftest import run


def _voucher(coordinator):
    client = coordinator.clients[0] if coordinator.clients else None
    if client is None:
        run(coordinator.async_create_appointment(
            treatment_id="trt_ingresso_90", start="2026-12-23T10:00:00+01:00", first_name="Ada", phone="333 1112223"))
        client = coordinator.clients[0]
    return run(coordinator.async_send_loyalty_voucher(client_id=client["id"]))["voucher"]


def test_unredeem_and_send_again(coordinator, sent, freeze) -> None:
    freeze("2026-12-22 08:30")
    voucher = _voucher(coordinator)
    assert voucher["status"] == "sent"
    run(coordinator.async_redeem_promo_voucher(voucher["id"]))
    with pytest.raises(ValidationError, match="annulla prima"):
        run(coordinator.async_send_promo_voucher_now(voucher["id"]))
    back = run(coordinator.async_unredeem_promo_voucher(voucher["id"]))
    assert back["status"] == "sent"
    stored = next(v for v in coordinator.promo_vouchers if v["id"] == voucher["id"])
    assert stored["redeemed_at"] == ""
    with pytest.raises(ValidationError, match="non è riscattato"):
        run(coordinator.async_unredeem_promo_voucher(voucher["id"]))
    sent.clear()
    result = run(coordinator.async_send_promo_voucher_now(voucher["id"]))
    assert result["sent"] == "whatsapp" and sent and voucher["code"] in sent[-1]["message"]


def test_newsletter_code_used_on_the_shop_stays_used(coordinator, freeze) -> None:
    freeze("2026-12-22 08:30")
    voucher = _voucher(coordinator)
    stored = next(v for v in coordinator.promo_vouchers if v["id"] == voucher["id"])
    stored.update(source="newsletter", status="redeemed", wp_used=True)
    with pytest.raises(ValidationError, match="shop"):
        run(coordinator.async_unredeem_promo_voucher(voucher["id"]))

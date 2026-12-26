"""3.33.0: «Invia IBAN» from any appointment, the balance by default."""

from __future__ import annotations

import pytest

from custom_components.spa_booking import services
from custom_components.spa_booking.exceptions import ValidationError

from .conftest import run

SPA = "trt_ingresso_90"


def _group(coordinator, people=2):
    entries = [{"start": "2026-11-16T15:00:00", "first_name": "Anna", "last_name": "Rossi", "phone": "347 1234567",
                "person": i, "price": 40} for i in range(people)]
    return run(coordinator.async_create_bookings([{"treatment_id": SPA, "entries": entries}]))["appointments"]


def test_balance_of_the_whole_booking(coordinator, freeze) -> None:
    freeze("2026-11-14 09:00")
    ids = [a["id"] for a in _group(coordinator)]
    run(coordinator.async_add_payment(ids[0], "cash", 30, "2026-11-14"))
    info = coordinator.bank_details_of(ids[1])
    assert sorted(info["appointment_ids"]) == sorted(ids)
    assert info["due"] == 50 and info["total"] == 80
    text = info["message"]
    assert "€ 50,00" in text and "IBAN: IT92Q0326882970052705511040" in text
    assert "Causale: Anna Rossi" in text and "16/11" in text
    assert "BIC" not in text  # no BIC set: its line goes


def test_send_records_on_every_appointment(coordinator, sent, freeze) -> None:
    freeze("2026-11-14 09:00")
    ids = [a["id"] for a in _group(coordinator)]
    coordinator._data["settings"]["deposit_bic"] = "BPMOIT22XXX"
    sent.clear()
    result = run(coordinator.async_send_bank_details(ids[0]))
    assert result["sent"] and result["amount"] == 80 and result["kind"] == "due"
    assert len(sent) == 1 and "BIC/SWIFT: BPMOIT22XXX" in sent[0]["message"]
    for aid in ids:
        stored = next(a for a in coordinator.appointments if a["id"] == aid)
        assert stored["bank_details_sent_at"] and stored["bank_details_amount"] == 80
        assert stored["bank_details_kind"] == "due"


def test_other_amount_and_edited_text(coordinator, sent, freeze) -> None:
    freeze("2026-11-14 09:00")
    ids = [a["id"] for a in _group(coordinator)]
    sent.clear()
    preview = run(coordinator.async_send_bank_details(ids[0], kind="other", amount=25, preview=True))
    assert "€ 25,00" in preview["message"] and not sent
    run(coordinator.async_send_bank_details(ids[0], kind="other", amount=25, message="Testo mio IBAN"))
    assert sent[-1]["message"] == "Testo mio IBAN"


def test_nothing_to_pay(coordinator, sent, freeze) -> None:
    freeze("2026-11-14 09:00")
    ids = [a["id"] for a in _group(coordinator)]
    run(coordinator.async_add_payment(ids[0], "cash", 80, "2026-11-14", appointment_ids=ids))
    sent.clear()
    with pytest.raises(ValidationError):
        run(coordinator.async_send_bank_details(ids[0]))
    assert not sent


def test_reception_only() -> None:
    assert services.SERVICE_LEVELS["send_bank_details"] == "operator"

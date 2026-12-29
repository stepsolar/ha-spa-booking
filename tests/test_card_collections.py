"""3.36.1: every collection of the dataset reaches the card's data."""

from __future__ import annotations

from pathlib import Path
import re

from custom_components.spa_booking import normalize

CARD = Path(__file__).parents[1] / "custom_components/spa_booking/frontend/spa-booking-card.js"
#: Kept on the server only (or read through their own services).
SERVER_ONLY = {"history", "audit", "schema_version", "wa_chats", "sync", "deleted", "meta", "operator_work"}


def test_card_copies_every_collection() -> None:
    text = CARD.read_text(encoding="utf-8")
    start = text.index('const response = await this._service("export_data");')
    block = text[start:start + 3000]
    copied = set(re.findall(r"\n\s+(\w+): data\.\1 \|\|", block))
    lists = {key for key, value in normalize.default_data().items() if isinstance(value, list)} - SERVER_ONLY
    assert {"subscriptions", "agencies"} <= copied
    assert lists <= copied, lists - copied

"""3.31.0: the reception is reminded of the requests to confirm; a shop
voucher with an arrival date becomes a request by itself."""

from __future__ import annotations

from .conftest import run
from .test_wp_shop import _item, shop  # noqa: F401 - the fixture

DESK = "393330000999"
MASSAGE = "trt_massaggio_relax_90"


def _desk(coordinator, **extra):
    run(coordinator.async_update_settings(web_notify_whatsapp=DESK, **extra))


def _to_desk(sent):
    return [m["message"] for m in sent if DESK in str(m["chat_id"])]


def _request(coordinator, date="2026-12-24", time="15:00"):
    return run(coordinator.async_create_request(
        first_name="Rita", last_name="Bianchi", phone="+39 347 3333333", date=date, people=2,
        entries=[{"treatment_id": MASSAGE, "time": time, "person": 0},
                 {"treatment_id": MASSAGE, "time": time, "person": 1}], notes="Anniversario"))


def test_first_again_and_last_call(coordinator, sent, freeze) -> None:
    freeze("2026-12-21 10:00")
    _desk(coordinator)
    request = _request(coordinator)
    sent.clear()
    freeze("2026-12-21 10:20")
    assert run(coordinator.async_request_reminders_tick())["sent"] == 0
    freeze("2026-12-21 10:31")
    assert run(coordinator.async_request_reminders_tick())["sent"] == 1
    text = _to_desk(sent)[-1]
    assert request["code"] in text and "Rita Bianchi" in text and "2 persone" in text and "Anniversario" in text
    # Deadline: 24 hours before Thursday 24 at 15:00.
    assert "Da confermare entro: mercoledì 23/12 ore 15:00" in text
    freeze("2026-12-21 18:00")
    assert run(coordinator.async_request_reminders_tick())["sent"] == 0
    freeze("2026-12-22 10:31")
    assert run(coordinator.async_request_reminders_tick())["sent"] == 1
    # Three hours before the deadline: the last call, once.
    freeze("2026-12-23 12:05")
    assert run(coordinator.async_request_reminders_tick())["sent"] == 1
    assert _to_desk(sent)[-1].startswith("⚠️ Ultimo avviso")
    freeze("2026-12-23 13:00")
    assert run(coordinator.async_request_reminders_tick())["sent"] == 0
    stored = next(r for r in coordinator.requests if r["id"] == request["id"])
    assert stored["reminders"] == 3 and stored["reminder_final"]


def test_stops_when_confirmed_at_night_and_when_off(coordinator, sent, freeze) -> None:
    freeze("2026-12-21 21:00")
    _desk(coordinator)
    request = _request(coordinator)
    freeze("2026-12-21 23:00")
    assert run(coordinator.async_request_reminders_tick())["skipped"] == "notte"
    stored = next(r for r in coordinator.requests if r["id"] == request["id"])
    stored["status"] = "confirmed"
    freeze("2026-12-22 09:00")
    assert run(coordinator.async_request_reminders_tick())["sent"] == 0
    stored["status"] = "pending"
    _desk(coordinator, request_reminder_enabled=False)
    assert run(coordinator.async_request_reminders_tick())["skipped"] == "spento"


def test_custom_text_and_preview(coordinator, freeze) -> None:
    freeze("2026-12-21 10:00")
    _desk(coordinator, request_deadline_hours=48)
    request = _request(coordinator)
    preview = run(coordinator.async_request_reminder_action("preview", request["id"], "{codice} {voucher}\nEntro {entro}"))
    assert preview["text"] == f"{request['code']}\nEntro martedì 22/12 ore 15:00"


def test_shop_voucher_with_arrival_becomes_a_request(coordinator, shop, sent, freeze) -> None:  # noqa: F811
    _desk(coordinator)
    shop["items"] = [_item(arrival_date="28/11/2026")]
    sent.clear()
    result = run(coordinator.async_wp_sync())
    assert result["requests"] == 1
    voucher = next(v for v in coordinator.vouchers if v["source"] == "wordpress")
    assert voucher["arrival_date"] == "2026-11-28" and voucher["request_id"]
    request = next(r for r in coordinator.requests if r["id"] == voucher["request_id"])
    assert request["date"] == "2026-11-28" and request["voucher_code"] == voucher["code"]
    assert request["created_by_name"] == "Shop online" and request["people"] == 2
    assert [e["person"] for e in request["entries"]] == [0, 1]
    client = next(c for c in coordinator.clients if c["id"] == request["client_id"])
    assert client["first_name"] == "Filippo"
    # The desk is told; the buyer gets no «richiesta ricevuta» with a made-up time.
    assert any("shop online" in m for m in _to_desk(sent))
    assert not any("3331234567" in str(m["chat_id"]) and "richiesta" in m["message"].lower() for m in sent)
    # Again: no second request.
    assert run(coordinator.async_wp_sync())["requests"] == 0


def test_arrival_parsing() -> None:
    from custom_components.spa_booking import wp_shop

    assert wp_shop.arrival_of({"arrival_date": "28/12/2026"}) == "2026-12-28"
    assert wp_shop.arrival_of({"arrival_date": "2026-12-28"}) == "2026-12-28"
    assert wp_shop.arrival_of({"arrival_date": "presto"}) == ""
    assert wp_shop.arrival_of({}) == ""


def test_arrival_parsing_words_and_time() -> None:
    """3.32.3: «28 dicembre 18.00», as the shop's free field holds it."""
    from custom_components.spa_booking import wp_shop

    item = {"arrival_date": "28 dicembre 18.00", "order_date": "2026-12-25T18:16:00+01:00"}
    assert (wp_shop.arrival_of(item), wp_shop.arrival_time_of(item)) == ("2026-12-28", "18:00")
    item = {"arrival_date": "lunedì 5 gennaio ore 10", "order_date": "2026-12-25T18:16:00+01:00"}
    assert (wp_shop.arrival_of(item), wp_shop.arrival_time_of(item)) == ("2027-01-05", "10:00")
    item = {"arrival_date": "28.12.26 alle 15:30"}
    assert (wp_shop.arrival_of(item), wp_shop.arrival_time_of(item)) == ("2026-12-28", "15:30")
    assert wp_shop.arrival_of({"arrival_date": "10 gennaio 2027, 11:00"}) == "2027-01-10"
    assert wp_shop.arrival_time_of({"arrival_date": "28/12/2026"}) == ""
    assert wp_shop.arrival_text_of({"arrival_date": " 28 dicembre 18.00 "}) == "28 dicembre 18.00"


def test_shop_voucher_with_written_arrival(coordinator, shop, sent, freeze) -> None:  # noqa: F811
    _desk(coordinator)
    shop["items"] = [_item(arrival_date="28 novembre 15.00")]
    result = run(coordinator.async_wp_sync())
    assert result["requests"] == 1
    voucher = next(v for v in coordinator.vouchers if v["source"] == "wordpress")
    assert (voucher["arrival_date"], voucher["arrival_time"]) == ("2026-11-28", "15:00")
    assert voucher["arrival_text"] == "28 novembre 15.00"
    request = next(r for r in coordinator.requests if r["id"] == voucher["request_id"])
    assert request["date"] == "2026-11-28" and request["entries"][0]["time"] == "15:00"
    assert "alle 15:00" in request["notes"]


def test_existing_voucher_gets_the_arrival_later(coordinator, shop, sent, freeze) -> None:  # noqa: F811
    """A voucher read before 3.32.3 (date unreadable) gets it at the next sync."""
    _desk(coordinator)
    run(coordinator.async_wp_sync())
    voucher = next(v for v in coordinator.vouchers if v["source"] == "wordpress")
    assert not voucher["arrival_date"]
    shop["items"] = [_item(arrival_date="28 novembre 15.00")]
    assert run(coordinator.async_wp_sync())["requests"] == 1
    assert voucher["arrival_date"] == "2026-11-28" and voucher["request_id"]


def _slots(coordinator, monkeypatch, times):
    async def availability(day, treatment_id, planned=None, strict=True):
        return {"slots": [{"time": t} for t in times]}

    monkeypatch.setattr(coordinator, "async_public_availability", availability)


def test_written_time_taken_uses_closest_free_time(coordinator, shop, sent, freeze, monkeypatch) -> None:  # noqa: F811
    """3.32.4: nobody free at 15:00: the closest free time, even an earlier one."""
    _desk(coordinator)
    _slots(coordinator, monkeypatch, ["11:00", "14:30", "16:00"])
    shop["items"] = [_item(arrival_date="28 novembre 15.00")]
    assert run(coordinator.async_wp_sync())["requests"] == 1
    voucher = next(v for v in coordinator.vouchers if v["source"] == "wordpress")
    request = next(r for r in coordinator.requests if r["id"] == voucher["request_id"])
    assert request["entries"][0]["time"] == "14:30"
    assert "alle 14:30, la prima ora libera più vicina" in request["notes"] and "28 novembre 15.00" in request["notes"]


def test_written_time_with_no_free_time_uses_opening(coordinator, shop, sent, freeze, monkeypatch) -> None:  # noqa: F811
    _desk(coordinator)
    _slots(coordinator, monkeypatch, [])
    shop["items"] = [_item(arrival_date="28 novembre 15.00")]
    assert run(coordinator.async_wp_sync())["requests"] == 1
    voucher = next(v for v in coordinator.vouchers if v["source"] == "wordpress")
    request = next(r for r in coordinator.requests if r["id"] == voucher["request_id"])
    assert "nessuna ora libera" in request["notes"]

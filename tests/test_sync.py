"""3.27.0: two Spa Booking linked, each keeping the other in step."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from custom_components.spa_booking import sync as sync_mod
from custom_components.spa_booking.const import KEY_APPOINTMENTS, KEY_SETTINGS
from custom_components.spa_booking.exceptions import ValidationError
from custom_components.spa_booking.normalize import default_data
from custom_components.spa_booking.scheduler import SpaBookingScheduler

from .conftest import _FakeStore, build_coordinator, run


def _pair(mode: str = "merge", sender_here: bool = False):
    """Hotel (connects) and home (listens), linked in memory."""
    seed = default_data(["Maria", "Giulia"])
    home = build_coordinator(seed)
    hotel = build_coordinator(seed)
    for c in (home, hotel):
        c._history_snap = {}
        c.sync = sync_mod.SyncEngine(None, c, store=_FakeStore())
    key = home.sync.new_link_key()

    async def post(body):
        assert hotel.sync.state["peer_key"] == key
        answer = await home.sync.async_handle({"instance": hotel.sync.instance,
                                               "sender": hotel.sync.state["sender"], **body})
        hotel.sync._peer(answer.get("instance"))
        hotel.sync._adopt_sender(answer.get("sender"))
        return answer

    hotel.sync._async_post = post
    run(hotel.sync.async_connect("http://casa:8123", key, mode, sender_here))
    return home, hotel


def _book(c, hour: int, operator: int = 0, day: str = "2026-12-20"):
    op = c.operators[operator]["id"]
    treatment = next(t for t in c.treatments if t["category_id"] == "cat_massaggi")
    return run(c.async_create_appointment(
        treatment_id=treatment["id"], start=datetime.fromisoformat(f"{day}T{hour:02d}:00:00"),
        first_name="Ada", last_name="Rossi", phone=f"+39333000{hour:04d}", operator_id=op,
    ))


@pytest.fixture(autouse=True)
def _clock(freeze):
    freeze("2026-12-08 10:00")


def test_booking_made_on_one_side_reaches_the_other(sent) -> None:
    home, hotel = _pair()
    _book(hotel, 10)
    assert run(hotel.sync.async_sync())["ok"]
    assert len(home.appointments) == 1
    appt = home.appointments[0]
    assert appt["id"] == hotel.appointments[0]["id"]
    # Clients came with it; nothing went back, nothing is pending.
    assert {c["id"] for c in home.clients} == {c["id"] for c in hotel.clients}
    assert hotel.sync.pending() == 0
    assert run(hotel.sync.async_sync())["sent"] == 0

    # Made at home: it reaches the hotel on the next call.
    _book(home, 15, operator=1)
    result = run(hotel.sync.async_sync())
    assert result["received"] >= 1
    assert len(hotel.appointments) == 2


def test_changes_and_cancellations_both_ways(sent) -> None:
    home, hotel = _pair()
    created = _book(hotel, 10)
    run(hotel.sync.async_sync())
    appt_id = hotel.appointments[0]["id"]
    run(home.async_cancel_appointment(appt_id, reason="Ospite malata"))
    run(hotel.sync.async_sync())
    assert hotel.appointments[0]["status"] == "cancelled"
    # The history written at home arrives as it is: no extra «Modificata».
    assert [h["action"] for h in hotel.appointments[0]["history"]] == [
        h["action"] for h in home.appointments[0]["history"]
    ]
    assert created


def test_deleted_record_is_deleted_on_the_other_side(sent) -> None:
    home, hotel = _pair()
    _book(hotel, 10)
    run(hotel.sync.async_sync())
    appt_id = home.appointments[0]["id"]
    run(home.async_cancel_appointment(appt_id))
    run(home.async_delete_appointment(appt_id))
    run(hotel.sync.async_sync())
    assert not [a for a in hotel.appointments if a["id"] == appt_id]


def test_price_list_and_settings_follow_but_local_ones_stay(sent) -> None:
    home, hotel = _pair()

    async def edit():
        async with home._lock:
            home.treatments[0]["price"] = 77.0
            home._data[KEY_SETTINGS]["appointment_reminder_hours"] = 36
            home._data[KEY_SETTINGS]["whatsapp_engine"] = "waha"
            home._data[KEY_SETTINGS]["smtp_password"] = "segreta"
            await home._async_save()

    run(edit())
    run(hotel.sync.async_sync())
    assert hotel.treatments[0]["price"] == 77.0
    assert hotel._data[KEY_SETTINGS]["appointment_reminder_hours"] == 36
    assert hotel._data[KEY_SETTINGS]["whatsapp_engine"] != "waha"
    assert hotel._data[KEY_SETTINGS].get("smtp_password") != "segreta"


def test_latest_change_wins(sent, freeze) -> None:
    home, hotel = _pair()
    _book(hotel, 10)
    run(hotel.sync.async_sync())
    appt_id = hotel.appointments[0]["id"]

    async def note(c, text):
        async with c._lock:
            c.appointments[0]["notes"] = text
            await c._async_save()

    freeze("2026-12-08 10:01")
    run(note(home, "da casa"))
    freeze("2026-12-08 10:02")
    run(note(hotel, "dall'hotel"))
    run(hotel.sync.async_sync())
    assert home.appointments[0]["notes"] == hotel.appointments[0]["notes"] == "dall'hotel"
    assert appt_id


def test_same_operator_same_hour_is_a_conflict_not_a_loss(sent) -> None:
    home, hotel = _pair()
    _book(hotel, 10)
    _book(home, 10)
    run(hotel.sync.async_sync())
    run(hotel.sync.async_sync())
    assert len(home.appointments) == len(hotel.appointments) == 2
    marked = [a for a in hotel.appointments if a.get("sync_conflict")]
    assert marked and "Stessa operatrice" in marked[0]["sync_conflict"]
    status = hotel.sync.status()
    assert status["conflicts"] and status["conflicts"][0]["code"]
    run(hotel.sync.async_resolve(marked[0]["id"]))
    run(hotel.sync.async_sync())
    assert not [a for a in home.appointments if a["id"] == marked[0]["id"] and a.get("sync_conflict")]


def test_who_sends_the_automatic_messages() -> None:
    home, hotel = _pair(sender_here=False)
    assert home.sync.is_sender() and not hotel.sync.is_sender()
    hotel.sync.set_sender(True)
    run(hotel.sync.async_sync())
    assert hotel.sync.is_sender() and not home.sync.is_sender()

    # The scheduler of the side that does not send runs no message job.
    scheduler = SpaBookingScheduler(None, home)
    called = []

    async def job():
        called.append(1)
        return {}

    home.async_send_reminders = job
    home.async_wp_tick = home.async_gdrive_tick = lambda: _done()
    result = run(scheduler.async_run(datetime(2026, 12, 8, 10, 0), force=True))
    assert not called and result["messages"]


async def _done():
    return {}


def test_copy_from_the_other_side(sent) -> None:
    seed = default_data(["Maria", "Giulia"])
    home = build_coordinator(seed)
    home._history_snap = {}
    home.sync = sync_mod.SyncEngine(None, home, store=_FakeStore())
    _book(home, 9)
    hotel = build_coordinator(default_data(["Anna"]))
    hotel._history_snap = {}
    hotel.sync = sync_mod.SyncEngine(None, hotel, store=_FakeStore())
    _book(hotel, 11)
    key = home.sync.new_link_key()

    async def post(body):
        answer = await home.sync.async_handle({"instance": hotel.sync.instance, **body})
        hotel.sync._peer(answer.get("instance"))
        return answer

    hotel.sync._async_post = post
    run(hotel.sync.async_connect("http://casa", key, "pull", False))
    assert [o["name"] for o in hotel.operators] == ["Maria", "Giulia"]
    assert [a["id"] for a in hotel.appointments] == [a["id"] for a in home.appointments]
    # Nothing to send back after a copy.
    assert run(hotel.sync.async_sync())["sent"] == 0


def test_bad_address_or_key_leaves_nothing_linked() -> None:
    c = build_coordinator()
    c.sync = sync_mod.SyncEngine(None, c, store=_FakeStore())

    async def refuse(body):
        raise ValidationError("Chiave non accettata dall'altro Spa Booking")

    c.sync._async_post = refuse
    with pytest.raises(ValidationError):
        run(c.sync.async_connect("http://altro", "x", "merge", False))
    assert not c.sync.active
    with pytest.raises(ValidationError):
        run(c.sync.async_connect("altro", "x", "merge", False))


def test_view_needs_the_key() -> None:
    import json as _json

    test_utils = pytest.importorskip("aiohttp.test_utils")
    from homeassistant.components.http import KEY_HASS
    from custom_components.spa_booking.const import DOMAIN

    c = build_coordinator()
    c.sync = sync_mod.SyncEngine(None, c, store=_FakeStore())

    def req(key, body):
        app = {KEY_HASS: type("H", (), {"data": {DOMAIN: c}})()}
        r = test_utils.make_mocked_request("POST", sync_mod.SYNC_URL, headers={"Authorization": f"Bearer {key}"}, app=app)

        async def text():
            return _json.dumps(body)

        r.text = text
        return r

    view = sync_mod.SpaBookingSyncView()
    assert run(view.post(req("x", {"op": "hello"}))).status == 404
    key = c.sync.new_link_key()
    assert run(view.post(req("bad", {"op": "hello"}))).status == 401
    resp = run(view.post(req(key, {"op": "hello", "instance": "abc"})))
    assert resp.status == 200 and _json.loads(resp.text)["instance"] == c.sync.instance


def test_unlinked_installation_always_sends() -> None:
    c = build_coordinator()
    c.sync = sync_mod.SyncEngine(None, c, store=_FakeStore())
    assert c.sync.is_sender()
    assert c.sync.note_local() == 0
    assert KEY_APPOINTMENTS in sync_mod.COLLECTIONS
    assert not sync_mod.shared_setting("gh_key") and sync_mod.shared_setting("cancel_message")
    assert timedelta  # imported for symmetry with the other tests

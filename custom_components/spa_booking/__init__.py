"""The SPA Booking integration.

Manages SPA appointments: treatments with their duration, operators, client
cards and a day agenda grouped by operator and category.
"""

from __future__ import annotations

import logging

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP, Platform
from homeassistant.core import Event, HomeAssistant

from .const import DOMAIN, EVENT_ANSWER_REQUEST
from .coordinator import SpaBookingCoordinator
from .exceptions import SpaBookingError
from .scheduler import SpaBookingScheduler
from . import messaging
from .services import async_register_services, async_unregister_services

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.CALENDAR]

SpaBookingConfigEntry = ConfigEntry[SpaBookingCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up the coordinator, platforms and services."""
    coordinator = SpaBookingCoordinator(hass, entry)
    # The code that runs now: an update that changes it needs a restart, one
    # that only changes the card or the website form does not (updates.py).
    from . import updates

    coordinator.code_fingerprint = await hass.async_add_executor_job(updates.code_fingerprint)
    await coordinator.async_load()

    entry.runtime_data = coordinator
    # Every WhatsApp sent lands in the card's WhatsApp tab (2.8.4).
    entry.async_on_unload(messaging.add_sent_listener(coordinator.record_outgoing_whatsapp))
    hass.data.setdefault(DOMAIN, coordinator)

    # Serve the management card to every Lovelace dashboard, so no manual
    # resource has to be added in the UI. It comes from our own HTTP view
    # (no-cache + ETag) instead of /local, whose month-long cache is why a
    # phone could keep showing an old card. The version comes from the settings
    # (fallback constant) so it can be bumped at runtime.
    if not hass.data.get(f"{DOMAIN}_card_view"):
        from .card_view import SpaBookingCardView

        hass.http.register_view(SpaBookingCardView())
        hass.data[f"{DOMAIN}_card_view"] = True

    # Serve the standalone HTML page for the SPA Booking interface
    if not hass.data.get(f"{DOMAIN}_page_view"):
        from .card_view import SpaBookingPageView

        hass.http.register_view(SpaBookingPageView())
        hass.data[f"{DOMAIN}_page_view"] = True

    # The hotel website's booking API: three unauthenticated views, guarded by
    # the shared token and by the switch in the card instead of by a session
    # (a foreign origin has none). Registered once, like the card view, so a
    # second config entry cannot claim the same paths twice.
    if not hass.data.get(f"{DOMAIN}_public_views"):
        from .public import (
            SpaBookingPublicAvailabilityView,
            SpaBookingPublicFormView,
            SpaBookingPublicRequestView,
            SpaBookingPublicTreatmentsView,
        )
        from .ai import SpaBookingAiCallView, SpaBookingAiMcpView, SpaBookingAiToolsView

        hass.http.register_view(SpaBookingPublicTreatmentsView)
        hass.http.register_view(SpaBookingPublicAvailabilityView)
        hass.http.register_view(SpaBookingPublicRequestView)
        hass.http.register_view(SpaBookingPublicFormView)
        # The AI assistant (3.20.0).
        hass.http.register_view(SpaBookingAiMcpView)
        hass.http.register_view(SpaBookingAiToolsView)
        hass.http.register_view(SpaBookingAiCallView)
        hass.data[f"{DOMAIN}_public_views"] = True

    # Where Google sends the browser back after «Accedi con Google» (2.4.2).
    if not hass.data.get(f"{DOMAIN}_google_view"):
        from .google_auth import GoogleCallbackView

        hass.http.register_view(GoogleCallbackView())
        hass.data[f"{DOMAIN}_google_view"] = True

    # The WordPress shop's ping for a paid order (2.7.0).
    if not hass.data.get(f"{DOMAIN}_wp_view"):
        from .wp_shop import WpNotifyView

        hass.http.register_view(WpNotifyView())
        hass.data[f"{DOMAIN}_wp_view"] = True

    # The unsubscribe page of the partner campaigns (2.6.0).
    if not hass.data.get(f"{DOMAIN}_unsub_view"):
        from .partner_unsub import PartnerPosterView, PartnerQrView, PartnerUnsubscribeView, SiteUnsubscribeView

        hass.http.register_view(PartnerUnsubscribeView())
        hass.http.register_view(SiteUnsubscribeView())
        hass.http.register_view(PartnerPosterView())
        hass.http.register_view(PartnerQrView())
        hass.data[f"{DOMAIN}_unsub_view"] = True

    add_extra_js_url(hass, coordinator.card_js_url())
    await coordinator._async_sync_card_resource()

    # The reply automations in packages/spa_booking.yaml translate an inbound
    # WhatsApp message, a WhatsApp reaction and a Telegram button press into
    # this one event, so the answer parsing lives here rather than in YAML.
    async def _on_answer_request(event: Event) -> None:
        data = dict(event.data)
        # Every WhatsApp received — a guest or an operator, an answer or not —
        # is kept in the conversation the card shows (2.8.4).
        if str(data.get("channel") or "") == "whatsapp":
            shown = str(data.get("text") or "").strip() or (
                f"Reazione {data.get('emoji')}" if data.get("emoji") else ""
            )
            try:
                coordinator.record_incoming_whatsapp(
                    str(data.get("chat_id") or ""), shown, str(data.get("operator_id") or "")
                )
            except Exception:  # noqa: BLE001 - the history must not break the handler
                _LOGGER.exception("Registrazione messaggio WhatsApp ricevuto fallita")
        # A guest answering SÌ / NO to «un altro giorno» (3.17.0).
        if str(data.get("channel") or "") == "whatsapp" and not data.get("operator_id") and data.get("text"):
            try:
                if await coordinator.async_low_spa_reply(str(data.get("chat_id") or ""), str(data.get("text") or "")):
                    return
            except Exception:  # noqa: BLE001 - the reply must not break the handler
                _LOGGER.exception("Risposta alla proposta di un altro giorno non gestita")
        # An informational word (AIUTO, OGGI, DOMANI, …) is not an answer:
        # it sends the operator the matching message instead.
        text = str(data.get("text") or "")
        if text:
            try:
                handled = await coordinator.async_send_operator_info(
                    str(data.get("channel") or ""), data.get("chat_id"), text
                )
            except SpaBookingError as err:
                _LOGGER.warning("Invio messaggio informativo fallito: %s", err)
                handled = False
            if handled:
                return
        answer = str(data.get("answer") or "")
        if not answer:
            answer = messaging.parse_reaction(str(data.get("emoji") or "")) or ""
        if not answer:
            answer = messaging.parse_answer(str(data.get("text") or "")) or ""
        if not answer:
            # A message that is not an answer is normal (chat between
            # operators), but when the desk wonders why a confirmation was
            # not read, a DEBUG line is invisible: log the sender and the
            # truncated text at WARNING so the cause is findable.
            _LOGGER.warning(
                "Messaggio %s da %s non riconosciuto come risposta: %r",
                data.get("source") or "sconosciuto",
                data.get("chat_id") or "?",
                (data.get("text") or data.get("emoji") or "")[:80],
            )
            # A WhatsApp message from a number that is not an operator is an
            # external request: save it for the sensor and fire the event
            # for the notification automation.
            if (
                str(data.get("channel") or "") == "whatsapp"
                and not data.get("operator_id")
            ):
                text = str(data.get("text") or "").strip()
                if text:
                    try:
                        await coordinator.async_add_external_message(
                            str(data.get("chat_id") or ""), text, record=False
                        )
                    except Exception:  # noqa: BLE001 - sensor update must not break the handler
                        _LOGGER.exception("Salvataggio messaggio esterno fallito")
            return
        try:
            result = await coordinator.async_answer_from_operator(
                answer,
                operator_id=data.get("operator_id"),
                chat_id=data.get("chat_id"),
                channel=data.get("channel"),
                appointment_id=data.get("appointment_id"),
                source=str(data.get("source") or "evento"),
                text=str(data.get("text") or ""),
            )
        except SpaBookingError as err:
            _LOGGER.warning("Risposta a un'offerta rifiutata: %s", err)
            return
        if not result.get("handled"):
            reason = str(result.get("reason") or "")
            if (
                str(data.get("channel") or "") == "whatsapp"
                and reason.startswith("Nessuna operatrice collegata")
            ):
                _LOGGER.warning(
                    "Messaggio WhatsApp da %s: nessuna operatrice riconosciuta",
                    data.get("chat_id") or "sconosciuto",
                )
            else:
                _LOGGER.warning("Risposta offerta non applicata: %s", reason)

    entry.async_on_unload(
        hass.bus.async_listen(EVENT_ANSWER_REQUEST, _on_answer_request)
    )

    # WhatsApp built into Spa Booking: started in the background, stopped
    # with the entry and when Home Assistant closes.
    await coordinator.async_apply_whatsapp_engine()
    entry.async_on_unload(coordinator.async_stop_whatsapp)
    # Telegram built into Spa Booking (2.9.0): started when a token is saved.
    await coordinator.async_apply_telegram()
    entry.async_on_unload(coordinator.async_stop_telegram)

    async def _on_stop(_event: Event) -> None:
        await coordinator.async_stop_whatsapp()
        await coordinator.async_stop_telegram()

    entry.async_on_unload(
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _on_stop)
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    async_register_services(hass)

    # Timed jobs (reminders, offers, reports, promo...) run inside the
    # integration: no YAML package is needed any more.
    # The link with another Spa Booking (3.27.0).
    from .sync import SpaBookingSyncView, SyncEngine

    engine = SyncEngine(hass, coordinator)
    await engine.async_load()
    coordinator.sync = engine
    entry.async_on_unload(engine.async_start())
    if not hass.data.get(f"{DOMAIN}_sync_view"):
        hass.http.register_view(SpaBookingSyncView())
        hass.data[f"{DOMAIN}_sync_view"] = True

    scheduler = SpaBookingScheduler(hass, coordinator)
    coordinator.scheduler = scheduler
    entry.async_on_unload(scheduler.async_start())
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry and its services."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        async_unregister_services(hass)
        hass.data.pop(DOMAIN, None)
    return unloaded
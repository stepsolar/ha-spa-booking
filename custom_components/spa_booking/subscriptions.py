"""Subscriptions («abbonamenti», 3.34.0).

A subscription is personal: one holder, or two for a couple. It covers one
or more treatments, each with its number of entries (10 spa entries, or 10
entries and 5 massages), and lasts one or two years. An entry is used when
the holder comes in («Registra entrata») on an appointment paid by the
subscription, by hand at the desk, or when the holder did not come and had
not told the spa («assente senza avviso»). After every use the holders get a
WhatsApp message with what is left.
"""

from __future__ import annotations

from datetime import timedelta
import logging
import secrets
from typing import Any

from homeassistant.util import dt as dt_util

from . import messaging
from .const import (
    DEFAULT_SUBSCRIPTION_EXPIRY_DAYS,
    DEFAULT_SUBSCRIPTION_EXPIRY_MESSAGE,
    DEFAULT_SUBSCRIPTION_SOLD_MESSAGE,
    DEFAULT_SUBSCRIPTION_USE_MESSAGE,
    KEY_SETTINGS,
    KEY_SUBSCRIPTIONS,
    STATUS_CANCELLED,
    SUBSCRIPTION_CODE_PREFIX,
)
from .exceptions import NotFoundError, ValidationError
from .normalize import _add_months, _new_voucher_code, _norm_date, _norm_subscription, _same_phone

_LOGGER = logging.getLogger(__name__)

#: Why an entry was used.
REASONS = {"entrata": "entrata", "manuale": "registrato a mano", "assenza": "assente senza avviso"}


def _day_it(value: str) -> str:
    return f"{value[8:10]}/{value[5:7]}/{value[:4]}" if len(value) >= 10 else value or "—"


class SubscriptionsMixin:
    """The subscriptions of the coordinator (``self`` is the coordinator)."""

    @property
    def subscriptions(self) -> list[dict[str, Any]]:
        """Every subscription sold."""
        return self._data.setdefault(KEY_SUBSCRIPTIONS, [])

    # ------------------------------------------------------------------
    # reading
    def _subscription(self, subscription_id: str) -> dict[str, Any]:
        found = next((s for s in self.subscriptions if s["id"] == subscription_id
                      or s["code"] == str(subscription_id or "").upper()), None)
        if found is None:
            raise NotFoundError("Abbonamento non trovato")
        return found

    @staticmethod
    def _subscription_used(subscription: dict[str, Any]) -> dict[str, int]:
        used: dict[str, int] = {}
        for use in subscription.get("uses") or []:
            if use.get("undone_at"):
                continue
            for treatment_id in use.get("treatment_ids") or []:
                used[treatment_id] = used.get(treatment_id, 0) + 1
        return used

    def subscription_left(self, subscription: dict[str, Any]) -> dict[str, int]:
        """Entries left per treatment."""
        used = self._subscription_used(subscription)
        return {item["treatment_id"]: max(0, item["total"] - used.get(item["treatment_id"], 0))
                for item in subscription.get("items") or []}

    def subscription_state(self, subscription: dict[str, Any], day: str = "") -> str:
        """«attivo», «esaurito» or «scaduto» (on ``day``, today by default)."""
        today = day or dt_util.now().date().isoformat()
        if subscription.get("expires_on") and subscription["expires_on"] < today:
            return "scaduto"
        if not any(self.subscription_left(subscription).values()):
            return "esaurito"
        return "attivo"

    def subscription_payload(self, subscription: dict[str, Any]) -> dict[str, Any]:
        names = {t["id"]: t["name"] for t in self.treatments}
        used = self._subscription_used(subscription)
        return {
            **subscription,
            "state": self.subscription_state(subscription),
            "items": [{**item, "name": names.get(item["treatment_id"], "trattamento"),
                       "used": min(item["total"], used.get(item["treatment_id"], 0)),
                       "left": max(0, item["total"] - used.get(item["treatment_id"], 0))}
                      for item in subscription.get("items") or []],
        }

    def _is_holder(self, subscription: dict[str, Any], client: dict[str, Any]) -> bool:
        """Whether the client of an appointment is one of the holders."""
        for holder in subscription.get("holders") or []:
            if holder.get("client_id") and holder["client_id"] == client.get("id"):
                return True
            if holder.get("phone") and client.get("phone") and _same_phone(holder["phone"], client["phone"]):
                return True
        return False

    def subscriptions_for(self, appointment_id: str) -> list[dict[str, Any]]:
        """The subscriptions that could pay this appointment."""
        appointment = self._find(self.appointments, appointment_id, "Appuntamento")
        client = self._client_of(appointment)
        day = str(appointment.get("start") or "")[:10]
        found = []
        for subscription in self.subscriptions:
            if self.subscription_state(subscription, day) != "attivo" or not self._is_holder(subscription, client):
                continue
            if self.subscription_left(subscription).get(appointment.get("treatment_id") or "", 0) > 0:
                found.append(subscription)
        return found

    def _client_of(self, appointment: dict[str, Any]) -> dict[str, Any]:
        return next((c for c in self.clients if c["id"] == appointment.get("client_id")), {})

    # ------------------------------------------------------------------
    # selling
    def _clean_holders(self, holders: list[dict[str, Any]], couple: bool) -> list[dict[str, Any]]:
        clean = []
        for holder in holders or []:
            name = str(holder.get("name") or "").strip()
            phone = str(holder.get("phone") or "").strip()
            if not name:
                continue
            client = next((c for c in self.clients if phone and c.get("phone") and _same_phone(c["phone"], phone)), None)
            clean.append({"name": name, "phone": phone, "client_id": client["id"] if client else ""})
        if not clean:
            raise ValidationError("Indica il titolare dell'abbonamento")
        if not clean[0]["phone"]:
            raise ValidationError("Indica il telefono del titolare: l'abbonamento è personale")
        if couple and len(clean) < 2:
            raise ValidationError("Per un abbonamento di coppia scrivi il nome di tutte e due le persone")
        return clean[: 2 if couple else 1]

    def _clean_items(self, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        known = {t["id"] for t in self.treatments}
        clean = []
        for item in items or []:
            treatment_id = str(item.get("treatment_id") or "")
            if treatment_id not in known:
                raise ValidationError("Trattamento dell'abbonamento non trovato")
            try:
                total = int(item.get("total") or 0)
            except (TypeError, ValueError):
                total = 0
            if total < 1:
                raise ValidationError("Indica quanti ingressi per ogni trattamento")
            if any(i["treatment_id"] == treatment_id for i in clean):
                raise ValidationError("Lo stesso trattamento è scelto due volte")
            clean.append({"treatment_id": treatment_id, "total": min(total, 999)})
        if not clean:
            raise ValidationError("Scegli almeno un trattamento")
        return clean

    async def async_create_subscription(
        self, holders: list[dict[str, Any]], items: list[dict[str, Any]], *, couple: bool = False,
        months: int = 12, expires_on: str = "", price: float | None = None, notes: str = "",
        user_id: str | None = None, created_by_name: str = "", send: bool = True,
    ) -> dict[str, Any]:
        """Sell a subscription; its holders get it on WhatsApp (``send``)."""
        created_by_name = str(created_by_name or "").strip()
        if not created_by_name:
            raise ValidationError("Indica chi ha creato l'abbonamento")
        clean_holders = self._clean_holders(holders, couple)
        clean_items = self._clean_items(items)
        today = dt_util.now().date()
        expiry = _norm_date(expires_on) if expires_on else _add_months(today, int(months or 12)).isoformat()
        if not expiry or expiry <= today.isoformat():
            raise ValidationError("La scadenza deve essere dopo oggi")
        async with self._lock:
            existing = {s["code"] for s in self.subscriptions}
            code = ""
            while not code or code in existing:
                code = f"{SUBSCRIPTION_CODE_PREFIX}{_new_voucher_code(set())[:6]}"
            subscription = _norm_subscription({
                "id": f"abb_{secrets.token_hex(6)}", "code": code, "couple": couple,
                "holders": clean_holders, "items": clean_items, "price": price,
                "valid_from": today.isoformat(), "expires_on": expiry,
                "created_at": dt_util.utcnow().isoformat(timespec="seconds"),
                "created_by": user_id or "", "created_by_name": created_by_name, "notes": notes,
            })
            self.subscriptions.append(subscription)
            await self._async_save()
        result = {"subscription": self.subscription_payload(subscription)}
        if send:
            result["sent"] = await self.async_send_subscription(subscription["id"])
        return result

    async def async_update_subscription(
        self, subscription_id: str, *, holders: list[dict[str, Any]] | None = None,
        expires_on: str | None = None, notes: str | None = None, price: float | None = None,
        items: list[dict[str, Any]] | None = None, edited_by: str = "",
    ) -> dict[str, Any]:
        """Change a subscription (administrators): holders, expiry, entries, notes."""
        subscription = self._subscription(subscription_id)
        async with self._lock:
            changes = []
            if holders is not None:
                clean = self._clean_holders(holders, subscription["couple"])
                if clean != subscription["holders"]:
                    subscription["holders"] = clean
                    changes.append("titolari")
            if expires_on is not None:
                day = _norm_date(expires_on)
                if not day:
                    raise ValidationError("Data di scadenza non valida")
                if day != subscription["expires_on"]:
                    subscription["expires_on"] = day
                    subscription["expiry_reminded_at"] = ""
                    changes.append("scadenza")
            if items is not None:
                clean_items = self._clean_items(items)
                used = self._subscription_used(subscription)
                for item in clean_items:
                    if item["total"] < used.get(item["treatment_id"], 0):
                        raise ValidationError("Gli ingressi non possono essere meno di quelli già usati")
                if any(used.get(t) for t in used if t not in {i["treatment_id"] for i in clean_items}):
                    raise ValidationError("Un trattamento già usato non si toglie")
                if clean_items != subscription["items"]:
                    subscription["items"] = clean_items
                    changes.append("ingressi")
            if notes is not None and notes.strip() != subscription["notes"]:
                subscription["notes"] = notes.strip()[:500]
                changes.append("note")
            if price is not None and price != subscription["price"]:
                subscription["price"] = round(float(price), 2)
                changes.append("prezzo")
            if changes:
                subscription["edits"] = [*subscription.get("edits", []), {
                    "at": dt_util.utcnow().isoformat(timespec="seconds"), "by": edited_by, "what": changes}][-20:]
                await self._async_save()
        return {"subscription": self.subscription_payload(subscription), "changed": changes}

    async def async_delete_subscription(self, subscription_id: str) -> dict[str, Any]:
        subscription = self._subscription(subscription_id)
        async with self._lock:
            for appointment in self.appointments:
                if appointment.get("subscription_id") == subscription["id"]:
                    self._unlink(appointment)
            self._data[KEY_SUBSCRIPTIONS] = [s for s in self.subscriptions if s["id"] != subscription["id"]]
            await self._async_save()
        return {"deleted": subscription["id"]}

    # ------------------------------------------------------------------
    # messages
    def _summary_lines(self, subscription: dict[str, Any]) -> str:
        payload = self.subscription_payload(subscription)
        unit = " (per 2 persone)" if subscription.get("couple") else ""
        return "\n".join(f"• {item['name']}{unit}: restano {item['left']} su {item['total']}"
                         for item in payload["items"])

    def format_subscription(self, kind: str, subscription: dict[str, Any], holder: dict[str, Any],
                            used: list[str] | None = None, reason: str = "") -> str:
        settings = self._data[KEY_SETTINGS]
        default = {"sold": DEFAULT_SUBSCRIPTION_SOLD_MESSAGE, "use": DEFAULT_SUBSCRIPTION_USE_MESSAGE,
                   "expiry": DEFAULT_SUBSCRIPTION_EXPIRY_MESSAGE}[kind]
        template = str(settings.get(f"subscription_{kind}_message") or "").strip() or default
        names = {t["id"]: t["name"] for t in self.treatments}
        left = sum(self.subscription_left(subscription).values())
        note = ""
        if kind == "use":
            if reason == "assenza":
                note = ("L'appuntamento non era stato disdetto e non ti abbiamo visto arrivare:"
                        " l'ingresso è stato scalato.")
            elif left == 0:
                note = "Hai usato tutti gli ingressi 💚 Se vuoi rinnovare l'abbonamento rispondi a questo messaggio."
            elif left == 1:
                note = "Ti resta l'ultimo ingresso: se vuoi rinnovare l'abbonamento chiedici pure."
        used_text = " e ".join(f"1 ingresso «{names.get(t, 'trattamento')}»" for t in used or []) or "1 ingresso"
        values = {
            "{nome}": str(holder.get("name") or "").split(" ")[0] or "ospite",
            "{codice}": subscription["code"],
            "{riepilogo}": self._summary_lines(subscription),
            "{titolari}": " e ".join(h["name"] for h in subscription.get("holders") or []),
            "{dal}": _day_it(subscription.get("valid_from") or ""),
            "{scadenza}": _day_it(subscription.get("expires_on") or ""),
            "{usati}": used_text,
            "{rimasti}": str(left),
            "{nota}": note,
        }
        lines = []
        for line in template.split("\n"):
            if "{nota}" in line and not note:
                continue
            for key, value in values.items():
                line = line.replace(key, value)
            lines.append(line)
        return "\n".join(lines).strip()

    async def _async_tell_holders(self, subscription: dict[str, Any], kind: str, **extra: Any) -> int:
        """WhatsApp to every holder with a phone; how many messages went."""
        sent = 0
        phones: list[str] = []
        for holder in subscription.get("holders") or []:
            phone = holder.get("phone") or ""
            if not phone and holder.get("client_id"):
                phone = next((c.get("phone") or "" for c in self.clients if c["id"] == holder["client_id"]), "")
            chat_id = messaging.whatsapp_chat_id(phone) if phone else ""
            if not chat_id or any(_same_phone(phone, other) for other in phones):
                continue
            phones.append(phone)
            text = self.format_subscription(kind, subscription, holder, **extra)
            try:
                result = await messaging.async_send_whatsapp(self.hass, chat_id, text, waha=self.waha)
            except Exception as err:  # noqa: BLE001
                _LOGGER.warning("Abbonamento %s: messaggio non inviato: %s", subscription["code"], err)
                continue
            sent += 1 if result.get("sent") else 0
        return sent

    async def async_send_subscription(self, subscription_id: str) -> int:
        """Send (again) the subscription to its holders."""
        subscription = self._subscription(subscription_id)
        sent = await self._async_tell_holders(subscription, "sold")
        if sent:
            async with self._lock:
                subscription["sold_sent_at"] = dt_util.utcnow().isoformat(timespec="seconds")
                await self._async_save()
        return sent

    async def async_subscription_expiry_tick(self) -> dict[str, Any]:
        """Remind once, ``subscription_expiry_days`` before, of entries left."""
        settings = self._data[KEY_SETTINGS]
        days = int(settings.get("subscription_expiry_days") or DEFAULT_SUBSCRIPTION_EXPIRY_DAYS)
        if not days or settings.get("subscription_notify") is False:
            return {"sent": 0}
        today = dt_util.now().date()
        horizon = (today + timedelta(days=days)).isoformat()
        sent = 0
        for subscription in list(self.subscriptions):
            if subscription.get("expiry_reminded_at") or self.subscription_state(subscription) != "attivo":
                continue
            if not subscription.get("expires_on") or subscription["expires_on"] > horizon:
                continue
            if await self._async_tell_holders(subscription, "expiry"):
                sent += 1
            async with self._lock:
                subscription["expiry_reminded_at"] = dt_util.utcnow().isoformat(timespec="seconds")
                await self._async_save()
        return {"sent": sent}

    # ------------------------------------------------------------------
    # using
    async def async_subscription_use(
        self, subscription_id: str, treatment_ids: list[str], *, by: str = "", reason: str = "manuale",
        appointment_ids: list[str] | None = None, day: str = "", notify: bool = True,
    ) -> dict[str, Any]:
        """Use one entry of each treatment given, and tell the holders."""
        subscription = self._subscription(subscription_id)
        if reason not in REASONS:
            raise ValidationError("Motivo non valido")
        when = _norm_date(day) or dt_util.now().date().isoformat()
        state = self.subscription_state(subscription, when)
        if state == "scaduto":
            raise ValidationError(f"L'abbonamento {subscription['code']} è scaduto il {_day_it(subscription['expires_on'])}")
        treatment_ids = [t for t in dict.fromkeys(treatment_ids or []) if t]
        if not treatment_ids:
            raise ValidationError("Scegli il trattamento da scalare")
        left = self.subscription_left(subscription)
        for treatment_id in treatment_ids:
            if treatment_id not in left:
                raise ValidationError("L'abbonamento non comprende questo trattamento")
            if left[treatment_id] <= 0:
                raise ValidationError("Non restano ingressi per questo trattamento")
        async with self._lock:
            use = {"id": f"use_{secrets.token_hex(4)}", "at": dt_util.utcnow().isoformat(timespec="seconds"),
                   "day": when, "treatment_ids": treatment_ids, "appointment_ids": list(appointment_ids or []),
                   "reason": reason, "by": str(by or "")[:80], "undone_at": "", "undone_by": ""}
            subscription["uses"] = [*subscription.get("uses", []), use][-500:]
            await self._async_save()
        sent = 0
        if notify and self._data[KEY_SETTINGS].get("subscription_notify") is not False:
            sent = await self._async_tell_holders(subscription, "use", used=treatment_ids, reason=reason)
        return {"subscription": self.subscription_payload(subscription), "use": use, "sent": sent}

    async def async_subscription_undo(self, subscription_id: str, use_id: str, by: str = "") -> dict[str, Any]:
        """Give an entry back (a use registered by mistake)."""
        subscription = self._subscription(subscription_id)
        async with self._lock:
            use = next((u for u in subscription.get("uses") or [] if u["id"] == use_id), None)
            if use is None:
                raise NotFoundError("Ingresso non trovato")
            if use.get("undone_at"):
                raise ValidationError("Questo ingresso è già stato annullato")
            use["undone_at"] = dt_util.utcnow().isoformat(timespec="seconds")
            use["undone_by"] = str(by or "")[:80]
            await self._async_save()
        return {"subscription": self.subscription_payload(subscription)}

    def _party_with(self, appointment: dict[str, Any]) -> list[dict[str, Any]]:
        """Its booking's appointments of the same treatment (a couple's pair)."""
        batch = appointment.get("batch_id")
        if not batch:
            return [appointment]
        return [a for a in self.appointments if a.get("batch_id") == batch
                and a.get("treatment_id") == appointment.get("treatment_id")
                and a.get("client_id") == appointment.get("client_id")
                and a.get("status") != STATUS_CANCELLED]

    @staticmethod
    def _unlink(appointment: dict[str, Any]) -> None:
        appointment["subscription_id"] = ""
        appointment["price"] = appointment.get("subscription_price_before")
        appointment["subscription_price_before"] = None

    async def async_link_subscription(self, appointment_id: str, subscription_id: str = "") -> dict[str, Any]:
        """Pay an appointment with a subscription, or take it off (``""``).

        Only a holder may use it (personal, not to be passed on). A couple's
        subscription pays both people of the booking, one entry for the two.
        """
        appointment = self._find(self.appointments, appointment_id, "Appuntamento")
        if not subscription_id:
            async with self._lock:
                for member in self._party_with(appointment):
                    if member.get("subscription_id") == appointment.get("subscription_id"):
                        self._unlink(member)
                await self._async_save()
            return self.appointment_payload(appointment)
        subscription = self._subscription(subscription_id)
        client = self._client_of(appointment)
        if not self._is_holder(subscription, client):
            names = " e ".join(h["name"] for h in subscription["holders"])
            raise ValidationError(f"L'abbonamento {subscription['code']} è personale: è di {names}, non cedibile a terzi")
        day = str(appointment.get("start") or "")[:10]
        if self.subscription_state(subscription, day) == "scaduto":
            raise ValidationError(f"L'abbonamento scade il {_day_it(subscription['expires_on'])}")
        if self.subscription_left(subscription).get(appointment.get("treatment_id") or "", 0) <= 0:
            raise ValidationError("L'abbonamento non ha ingressi per questo trattamento")
        party = self._party_with(appointment)
        members = sorted(party, key=lambda a: a.get("person") or 0)[: 2 if subscription["couple"] else 1]
        if appointment not in members:
            members = [appointment, *members][: 2 if subscription["couple"] else 1]
        async with self._lock:
            for member in members:
                if member.get("subscription_id") != subscription["id"]:
                    member["subscription_price_before"] = member.get("price")
                    member["subscription_id"] = subscription["id"]
                    member["price"] = 0.0
            await self._async_save()
        return self.appointment_payload(appointment)

    def _use_of(self, subscription: dict[str, Any], appointment_id: str) -> dict[str, Any] | None:
        return next((u for u in subscription.get("uses") or []
                     if appointment_id in u.get("appointment_ids", []) and not u.get("undone_at")), None)

    async def async_subscription_arrival(self, appointment: dict[str, Any], arrived: bool, by: str = "") -> None:
        """«Registra entrata» uses the entry; undoing it gives it back."""
        subscription_id = appointment.get("subscription_id")
        if not subscription_id:
            return
        subscription = next((s for s in self.subscriptions if s["id"] == subscription_id), None)
        if subscription is None:
            return
        use = self._use_of(subscription, appointment["id"])
        if not arrived:
            if use is not None and use.get("reason") == "entrata":
                await self.async_subscription_undo(subscription["id"], use["id"], by=by)
            return
        if use is not None:
            return  # the other person of a couple already used the entry
        pair = [a["id"] for a in self._party_with(appointment) if a.get("subscription_id") == subscription["id"]]
        try:
            await self.async_subscription_use(
                subscription["id"], [appointment.get("treatment_id") or ""], by=by, reason="entrata",
                appointment_ids=pair or [appointment["id"]], day=str(appointment.get("start") or "")[:10])
        except ValidationError as err:
            _LOGGER.warning("Abbonamento %s: ingresso non scalato: %s", subscription["code"], err)

    async def async_subscription_absent(self, appointment_id: str, by: str = "") -> dict[str, Any]:
        """The holder did not come and had not told: the entry is used."""
        appointment = self._find(self.appointments, appointment_id, "Appuntamento")
        subscription_id = appointment.get("subscription_id")
        if not subscription_id:
            raise ValidationError("L'appuntamento non è pagato con un abbonamento")
        if appointment.get("checked_in"):
            raise ValidationError("L'ingresso è già registrato")
        subscription = self._subscription(subscription_id)
        if self._use_of(subscription, appointment["id"]) is not None:
            raise ValidationError("L'ingresso di questo appuntamento è già scalato")
        pair = [a["id"] for a in self._party_with(appointment) if a.get("subscription_id") == subscription["id"]]
        return await self.async_subscription_use(
            subscription["id"], [appointment.get("treatment_id") or ""], by=by, reason="assenza",
            appointment_ids=pair or [appointment["id"]], day=str(appointment.get("start") or "")[:10])

    def subscription_by_code(self, code: str) -> dict[str, Any] | None:
        return next((s for s in self.subscriptions if s["code"] == str(code or "").strip().upper()), None)

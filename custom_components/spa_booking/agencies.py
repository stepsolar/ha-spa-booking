"""Agencies («Agenzie», 3.36.0).

Travel agencies and other businesses that send guests. Each one has its
logo, its contacts and its commission; an appointment names the agency that
brought it, and the Agenda shows the agency's logo on it. A list of agencies
is imported from a CSV filled in from the downloadable model.
"""

from __future__ import annotations

import re
from typing import Any

from homeassistant.util import dt as dt_util

from .const import KEY_AGENCIES
from .exceptions import ValidationError
from .normalize import _norm_agency

#: The logo: a small picture made by the card (at most about 90 KB).
_LOGO_RE = re.compile(r"^data:image/(png|jpeg|webp|svg\+xml);base64,[A-Za-z0-9+/=]+$")
LOGO_MAX = 120_000
FIELDS = ("name", "contact_name", "phone", "email", "city", "address", "vat", "notes")


class AgenciesMixin:
    """The agencies of the coordinator (``self`` is the coordinator)."""

    @property
    def agencies(self) -> list[dict[str, Any]]:
        return self._data.setdefault(KEY_AGENCIES, [])

    def _agency_id_of(self, value: Any) -> str:
        """The id of an existing agency, or "" (unknown ids are dropped)."""
        value = str(value or "").strip()
        return value if value and any(a["id"] == value for a in self.agencies) else ""

    @staticmethod
    def _clean_agency(data: dict[str, Any], current: dict[str, Any] | None) -> dict[str, Any]:
        merged = dict(current or {})
        for key in FIELDS:
            if key in data and data[key] is not None:
                merged[key] = str(data[key]).strip()
        if "commission_pct" in data and data["commission_pct"] not in (None, ""):
            try:
                pct = float(str(data["commission_pct"]).replace(",", ".").replace("%", ""))
            except ValueError as err:
                raise ValidationError("Commissione non valida") from err
            if not 0 <= pct <= 100:
                raise ValidationError("La commissione va da 0 a 100%")
            merged["commission_pct"] = round(pct, 2)
        elif "commission_pct" in data:
            merged["commission_pct"] = 0.0
        if "active" in data and data["active"] is not None:
            merged["active"] = bool(data["active"])
        if "logo" in data and data["logo"] is not None:
            logo = str(data["logo"]).strip()
            if logo and (len(logo) > LOGO_MAX or not _LOGO_RE.match(logo)):
                raise ValidationError("Logo non valido o troppo grande: usa un'immagine PNG o JPG")
            merged["logo"] = logo
        if not str(merged.get("name") or "").strip():
            raise ValidationError("Scrivi il nome dell'agenzia")
        email = str(merged.get("email") or "").strip().lower()
        if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ValidationError("Email dell'agenzia non valida")
        merged["email"] = email
        return _norm_agency(merged)

    async def async_save_agency(self, data: dict[str, Any]) -> dict[str, Any]:
        """Add an agency, or change one (``id``)."""
        async with self._lock:
            agency_id = str(data.get("id") or "")
            current = next((a for a in self.agencies if a["id"] == agency_id), None) if agency_id else None
            if agency_id and current is None:
                raise ValidationError("Agenzia non trovata")
            agency = self._clean_agency(data, current)
            name_key = agency["name"].lower()
            if any(a["id"] != agency["id"] and a["name"].lower() == name_key
                   and (a.get("city") or "").lower() == (agency.get("city") or "").lower() for a in self.agencies):
                raise ValidationError(f"C'è già un'agenzia «{agency['name']}»")
            if current is None:
                agency["created_at"] = dt_util.utcnow().isoformat(timespec="seconds")
                self.agencies.append(agency)
            else:
                current.clear()
                current.update(agency)
                agency = current
            await self._async_save()
        return {"agency": agency}

    async def async_delete_agency(self, agency_id: str) -> dict[str, Any]:
        """Delete an agency; its appointments keep everything but the link."""
        async with self._lock:
            if not any(a["id"] == agency_id for a in self.agencies):
                raise ValidationError("Agenzia non trovata")
            self._data[KEY_AGENCIES] = [a for a in self.agencies if a["id"] != agency_id]
            for appointment in self.appointments:
                if appointment.get("agency_id") == agency_id:
                    appointment["agency_id"] = ""
            await self._async_save()
        return {"id": agency_id}

    async def async_import_agencies(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        """Add many agencies at once, from the model filled in (CSV).

        The same email, or without one the same name in the same town, is the
        same agency: it is not added twice, and only gets the fields it lacked.
        """
        added = updated = skipped = 0
        errors: list[str] = []
        async with self._lock:
            for index, raw in enumerate(rows[:2000]):
                if not isinstance(raw, dict) or not str(raw.get("name") or "").strip():
                    skipped += 1
                    continue
                row = {key: str(raw.get(key) or "").strip() for key in FIELDS}
                row["commission_pct"] = str(raw.get("commission_pct") or "").strip()
                email = row["email"].lower()
                current = next((a for a in self.agencies if email and a.get("email") == email), None) or next(
                    (a for a in self.agencies if a["name"].lower() == row["name"].lower()
                     and (a.get("city") or "").lower() == row["city"].lower()), None)
                try:
                    if current is None:
                        agency = self._clean_agency({**row, "commission_pct": row["commission_pct"] or None}, None)
                        agency["created_at"] = dt_util.utcnow().isoformat(timespec="seconds")
                        self.agencies.append(agency)
                        added += 1
                        continue
                    missing = {k: v for k, v in row.items() if v and not str(current.get(k) or "").strip()
                               and not (k == "commission_pct" and current.get("commission_pct"))}
                    if missing:
                        current.update(self._clean_agency(missing, current))
                        updated += 1
                    else:
                        skipped += 1
                except ValidationError as err:
                    skipped += 1
                    errors.append(f"Riga {index + 2}: {err}")
            await self._async_save()
        return {"added": added, "updated": updated, "skipped": skipped, "errors": errors[:20]}

    async def async_set_appointment_agency(self, appointment_id: str, agency_id: str) -> dict[str, Any]:
        """Name (or clear) the agency of a booking and of its whole party."""
        async with self._lock:
            appointment = self._find(self.appointments, appointment_id, "Appuntamento")
            target = self._agency_id_of(agency_id)
            if agency_id and not target:
                raise ValidationError("Agenzia non trovata")
            batch = appointment.get("batch_id")
            changed = 0
            for item in self.appointments:
                if item is appointment or (batch and item.get("batch_id") == batch):
                    item["agency_id"] = target
                    changed += 1
            await self._async_save()
        return {"changed": changed, "agency_id": target}

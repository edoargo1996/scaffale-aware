from __future__ import annotations

from datetime import date, timedelta
import re
from dateutil import parser as date_parser

from app.models import PantryItem

DATE_REGEX = re.compile(r"\b(\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)\b")

DEFAULT_SHELF_DAYS = {
    "pasta": 180,
    "riso": 365,
    "passata": 365,
    "latte": 10,
    "uova": 21,
    "tonno": 365,
    "fagioli": 365,
    "farina": 180,
    "olio": 365,
    "biscotti": 120,
}

KNOWN_PRODUCTS = list(DEFAULT_SHELF_DAYS.keys())


def _detect_product(line: str) -> str | None:
    l = line.lower()
    for p in KNOWN_PRODUCTS:
        if p in l:
            return p
    return None


def _parse_date(line: str) -> date | None:
    m = DATE_REGEX.search(line)
    if not m:
        return None
    raw = m.group(1)
    try:
        dt = date_parser.parse(raw, dayfirst=True)
        return dt.date()
    except Exception:
        return None


def parse_pantry_items(raw_text: str, today: date | None = None) -> list[PantryItem]:
    today = today or date.today()
    items: list[PantryItem] = []

    for line in [x.strip() for x in raw_text.splitlines() if x.strip()]:
        product = _detect_product(line)
        if not product:
            continue

        expiry = _parse_date(line)
        estimated = False
        if expiry is None:
            expiry = today + timedelta(days=DEFAULT_SHELF_DAYS.get(product, 60))
            estimated = True

        days = (expiry - today).days
        if days < 0:
            status = "expired"
        elif days <= 5:
            status = "expiring"
        else:
            status = "fresh"

        items.append(
            PantryItem(
                name=product,
                detected_text=line,
                expiry_date=expiry,
                estimated_expiry=estimated,
                status=status,
                days_to_expiry=days,
            )
        )

    # fallback se OCR non trova nulla: item sconosciuto
    if not items and raw_text.strip():
        items.append(
            PantryItem(
                name="prodotto-non-riconosciuto",
                detected_text=raw_text[:120],
                status="unknown",
                estimated_expiry=True,
            )
        )

    return items

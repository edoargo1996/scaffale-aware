from __future__ import annotations

from urllib.parse import quote_plus

from app.models import PantryItem, ReorderSuggestion


RETAILERS = {
    "Esselunga": "https://www.esselungaacasa.it/ecommerce/nav/search?query=",
    "Conad": "https://spesaonline.conad.it/search?query=",
}


def build_reorder_suggestions(items: list[PantryItem]) -> list[ReorderSuggestion]:
    output: list[ReorderSuggestion] = []
    seen = set()
    for item in items:
        if item.name in seen:
            continue
        if item.status not in {"expired", "expiring"}:
            continue
        seen.add(item.name)
        links = {name: f"{base}{quote_plus(item.name)}" for name, base in RETAILERS.items()}
        reason = "Scaduto" if item.status == "expired" else "In scadenza entro 5 giorni"
        output.append(
            ReorderSuggestion(
                item_name=item.name,
                reason=reason,
                suggested_quantity="1 confezione",
                retailer_links=links,
            )
        )
    return output

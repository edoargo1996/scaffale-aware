from __future__ import annotations

import json
from pathlib import Path

from app.models import PantryItem, RecipeSuggestion


DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "recipes.json"


def _load_recipes() -> list[dict]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def suggest_recipes(items: list[PantryItem], limit: int = 5) -> list[RecipeSuggestion]:
    pantry_names = {i.name.lower() for i in items}
    urgent_names = {i.name.lower() for i in items if i.status in {"expiring", "expired"}}
    recipes = _load_recipes()

    scored = []
    for recipe in recipes:
        ingredients = {x.lower() for x in recipe["ingredients"]}
        matched = len(ingredients & pantry_names)
        urgent_matched = len(ingredients & urgent_names)
        if matched == 0:
            continue
        score = matched + (urgent_matched * 1.5)
        scored.append((score, recipe))

    scored.sort(key=lambda x: x[0], reverse=True)
    out: list[RecipeSuggestion] = []
    for score, r in scored[:limit]:
        out.append(
            RecipeSuggestion(
                title=r["title"],
                ingredients=r["ingredients"],
                instructions=r["instructions"],
                use_now_score=float(score),
            )
        )
    return out

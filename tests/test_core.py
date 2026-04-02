from datetime import date
from fastapi.testclient import TestClient

from app.main import app
from app.services.pantry import parse_pantry_items
from app.services.recipe_engine import suggest_recipes
from app.services.reorder import build_reorder_suggestions


client = TestClient(app)


def test_parse_pantry_items_detects_product_and_date():
    text = "Pasta Barilla scade 02/04/2026"
    items = parse_pantry_items(text, today=date(2026, 4, 1))
    assert len(items) == 1
    assert items[0].name == "pasta"
    assert items[0].status == "expiring"


def test_recipe_and_reorder_pipeline():
    text = "Tonno pinna gialla 01/04/2026\nPasta 03/04/2026"
    items = parse_pantry_items(text, today=date(2026, 4, 1))
    recipes = suggest_recipes(items)
    reorder = build_reorder_suggestions(items)

    assert recipes
    assert any(r.item_name == "tonno" for r in reorder)


def test_analyze_api_with_text_only():
    res = client.post(
        "/api/analyze",
        data={"raw_text": "Latte fresco 01/04/2026\nUova 06/04/2026"},
    )
    assert res.status_code == 200
    payload = res.json()
    assert "items" in payload
    assert len(payload["items"]) >= 1

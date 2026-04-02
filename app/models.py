from datetime import date
from pydantic import BaseModel, Field


class PantryItem(BaseModel):
    name: str
    detected_text: str | None = None
    expiry_date: date | None = None
    estimated_expiry: bool = False
    status: str = Field(description="fresh|expiring|expired|unknown")
    days_to_expiry: int | None = None


class RecipeSuggestion(BaseModel):
    title: str
    ingredients: list[str]
    instructions: str
    use_now_score: float


class ReorderSuggestion(BaseModel):
    item_name: str
    reason: str
    suggested_quantity: str
    retailer_links: dict[str, str]


class AnalysisResponse(BaseModel):
    items: list[PantryItem]
    recipes: list[RecipeSuggestion]
    reorder: list[ReorderSuggestion]

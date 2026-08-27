import uuid
from datetime import datetime

from pydantic import BaseModel


class PriceOption(BaseModel):
    product_id: uuid.UUID
    store_name: str
    product_name: str
    unit_price: float
    currency: str
    quantity: float
    total_price: float
    availability: bool
    url: str
    scraped_at: datetime


class MaterialPriceComparison(BaseModel):
    material_id: uuid.UUID
    material_name: str
    quantity: float
    unit: str
    # Sorted cheapest first; empty if no matching product has been scraped yet.
    options: list[PriceOption]


class StoreScenario(BaseModel):
    store_name: str
    total_price: float
    currency: str
    covers_all_materials: bool
    missing_materials: list[str]


class PriceComparisonResult(BaseModel):
    materials: list[MaterialPriceComparison]
    # Sum of the cheapest option per material, mixing stores freely.
    cheapest_mixed_total: float | None
    # Per-store total assuming everything is bought there (best-effort: only
    # counts materials that store actually has a matching product for).
    same_store_scenarios: list[StoreScenario]
    best_same_store: StoreScenario | None
    savings_vs_most_expensive_single_store: float | None

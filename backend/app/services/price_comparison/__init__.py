"""Per-project price comparison: matches scraped products to each computed
material (by keyword, since there's no reliable cross-store EAN dedup in
the MVP — see spec.md §Phase 5) and builds "cheapest mixing stores" and
"everything at one store" scenarios.
"""

import re
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.price import Price
from app.db.models.product import Product
from app.db.models.project import Project
from app.db.models.store import Store
from app.schemas.price_comparison import (
    MaterialPriceComparison,
    PriceComparisonResult,
    PriceOption,
    StoreScenario,
)

_STOPWORDS = {"à", "de", "du", "la", "le", "les", "des", "et"}


def _keywords(name: str) -> list[str]:
    words = re.findall(r"[a-zàâäéèêëïîôöùûüç]+", name.lower())
    return [w for w in words if w not in _STOPWORDS and len(w) > 2]


def _latest_price_by_product(
    db: Session, product_ids: list[uuid.UUID]
) -> dict[uuid.UUID, Price]:
    if not product_ids:
        return {}
    rows = db.scalars(
        select(Price).where(Price.product_id.in_(product_ids)).order_by(Price.scraped_at.desc())
    )
    latest: dict[uuid.UUID, Price] = {}
    for price in rows:
        latest.setdefault(price.product_id, price)  # first hit per id = most recent
    return latest


def _match_products(db: Session, material_name: str) -> list[Product]:
    keywords = _keywords(material_name)
    if not keywords:
        return []
    products = db.scalars(select(Product).join(Store).where(Store.is_active.is_(True))).all()
    return [p for p in products if all(kw in p.name.lower() for kw in keywords)]


def compare_prices_for_project(db: Session, project: Project) -> PriceComparisonResult:
    materials: list[MaterialPriceComparison] = []
    # store_name -> {material_id: cheapest total at that store for that material}
    per_store_totals: dict[str, dict[uuid.UUID, float]] = {}

    for pm in project.materials:
        matched = _match_products(db, pm.material_template.name)
        latest_prices = _latest_price_by_product(db, [p.id for p in matched])

        options: list[PriceOption] = []
        for product in matched:
            price = latest_prices.get(product.id)
            if price is None:
                continue
            total = float(price.price) * float(pm.quantity)
            options.append(
                PriceOption(
                    product_id=product.id,
                    store_name=product.store.name,
                    product_name=product.name,
                    unit_price=float(price.price),
                    currency=price.currency,
                    quantity=float(pm.quantity),
                    total_price=total,
                    availability=price.availability,
                    url=price.url,
                    scraped_at=price.scraped_at,
                )
            )
            store_totals = per_store_totals.setdefault(product.store.name, {})
            existing = store_totals.get(pm.id)
            store_totals[pm.id] = total if existing is None else min(existing, total)

        options.sort(key=lambda o: o.total_price)
        materials.append(
            MaterialPriceComparison(
                material_id=pm.id,
                material_name=pm.material_template.name,
                quantity=float(pm.quantity),
                unit=pm.unit,
                options=options,
            )
        )

    cheapest_mixed_total = None
    if materials and all(m.options for m in materials):
        cheapest_mixed_total = sum(m.options[0].total_price for m in materials)

    all_material_ids = {m.material_id for m in materials}
    same_store_scenarios = [
        StoreScenario(
            store_name=store_name,
            total_price=sum(totals_by_material.values()),
            currency="EUR",
            covers_all_materials=set(totals_by_material) == all_material_ids,
            missing_materials=[
                m.material_name for m in materials if m.material_id not in totals_by_material
            ],
        )
        for store_name, totals_by_material in per_store_totals.items()
    ]
    same_store_scenarios.sort(key=lambda s: s.total_price)

    complete_scenarios = [s for s in same_store_scenarios if s.covers_all_materials]
    best_same_store = complete_scenarios[0] if complete_scenarios else None

    savings = None
    if cheapest_mixed_total is not None and complete_scenarios:
        most_expensive = max(s.total_price for s in complete_scenarios)
        savings = round(most_expensive - cheapest_mixed_total, 2)

    return PriceComparisonResult(
        materials=materials,
        cheapest_mixed_total=cheapest_mixed_total,
        same_store_scenarios=same_store_scenarios,
        best_same_store=best_same_store,
        savings_vs_most_expensive_single_store=savings,
    )

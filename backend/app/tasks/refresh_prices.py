"""RQ job: scrape a store for every seeded material name and persist the
results. Enqueue with `get_queue().enqueue(refresh_prices_for_store,
"brico")`. In production, a periodic trigger (cron hitting the admin
endpoint, or rq-scheduler) calls this every 24-48h per the spec — no
scheduler is wired up in this MVP, since RQ itself doesn't include one.
"""

import asyncio
import logging

from sqlalchemy import select

from app.db.models.material_template import MaterialTemplate
from app.db.models.store import Store
from app.db.session import SessionLocal
from app.services.price_persistence import persist_scraped_products
from app.services.scrapers import SCRAPERS
from app.services.scrapers.base import Product

logger = logging.getLogger(__name__)


async def _scrape_all_queries(store_slug: str, queries: list[str]) -> list[Product]:
    scraper_cls = SCRAPERS[store_slug]
    results: list[Product] = []
    async with scraper_cls() as scraper:
        for query in queries:
            try:
                results.extend(await scraper.search_products(query))
            except Exception:
                logger.exception("Scraping '%s' on %s failed", query, store_slug)
    return results


def refresh_prices_for_store(store_slug: str) -> int:
    """RQ job entrypoint — a plain sync callable, since that's what RQ
    expects; the actual scraping is async and run via asyncio.run(). Returns
    the number of prices recorded."""
    if store_slug not in SCRAPERS:
        raise ValueError(f"No scraper registered for store '{store_slug}'")

    db = SessionLocal()
    try:
        store = db.scalar(select(Store).where(Store.name.ilike(store_slug)))
        if store is None:
            raise ValueError(f"Store '{store_slug}' is not seeded (run app/db/seed.py)")

        queries = list(db.scalars(select(MaterialTemplate.name).distinct()))
        products = asyncio.run(_scrape_all_queries(store_slug, queries))
        return persist_scraped_products(db, store, products)
    finally:
        db.close()

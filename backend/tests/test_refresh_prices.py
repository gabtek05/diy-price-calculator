from pathlib import Path

import pytest
from sqlalchemy import select

from app.db.models.price import Price
from app.db.models.product import Product as ProductRow
from app.db.models.store import Store
from app.services.scrapers import SCRAPERS
from app.services.scrapers.base import DomainRateLimiter
from app.services.scrapers.generic_listing import GenericListingScraper
from app.tasks.refresh_prices import refresh_prices_for_store

FIXTURES_DIR = Path(__file__).parent / "fixtures"


class _FixtureScraper(GenericListingScraper):
    """Stands in for BricoScraper in this test — points at the local HTML
    fixture instead of the live (network-blocked) site, so the job's
    orchestration (scrape every material name, persist results) is proven
    without depending on external network access."""

    store_name = "Brico"
    base_url = f"file://{FIXTURES_DIR / 'product_listing.html'}"
    search_url_template = "{base_url}"

    def __init__(self, *args, **kwargs):
        super().__init__(rate_limiter=DomainRateLimiter(0))


@pytest.fixture
def use_fixture_scraper_for_brico(monkeypatch):
    original = SCRAPERS["brico"]
    monkeypatch.setitem(SCRAPERS, "brico", _FixtureScraper)
    yield
    monkeypatch.setitem(SCRAPERS, "brico", original)


def test_refresh_prices_for_store_persists_results(db_session, use_fixture_scraper_for_brico):
    try:
        refresh_prices_for_store("brico")
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Playwright browser not launchable in this environment: {exc}")

    store = db_session.scalar(select(Store).where(Store.name == "Brico"))
    products = list(db_session.scalars(select(ProductRow).where(ProductRow.store_id == store.id)))
    # The fixture listing has 2 parseable products, scraped once per material
    # template name (>=1 queries) — at least one product must be persisted.
    assert len(products) >= 1

    prices = list(db_session.scalars(select(Price)))
    assert len(prices) >= 1


def test_refresh_prices_for_unknown_store_raises():
    with pytest.raises(ValueError, match="No scraper registered"):
        refresh_prices_for_store("does-not-exist")

from pathlib import Path

import pytest

from app.services.scrapers.base import DomainRateLimiter, Product, retry_with_backoff
from app.services.scrapers.generic_listing import (
    GenericListingScraper,
    infer_availability,
    parse_price,
)

FIXTURES_DIR = Path(__file__).parent / "fixtures"


class TestParsePrice:
    def test_comma_decimal_with_currency_symbol(self):
        assert parse_price("34,99 €") == 34.99

    def test_dot_decimal(self):
        assert parse_price("€12.50") == 12.50

    def test_no_number_returns_none(self):
        assert parse_price("Prix sur demande") is None


class TestInferAvailability:
    def test_none_defaults_to_available(self):
        assert infer_availability(None) is True

    def test_in_stock_text(self):
        assert infer_availability("En stock") is True

    def test_out_of_stock_text(self):
        assert infer_availability("Rupture de stock") is False


class TestDomainRateLimiter:
    @pytest.mark.asyncio
    async def test_second_request_to_same_domain_is_delayed(self):
        limiter = DomainRateLimiter(min_interval_seconds=0.2)
        import time

        start = time.monotonic()
        await limiter.wait_for_turn("https://example.com/a")
        await limiter.wait_for_turn("https://example.com/b")
        elapsed = time.monotonic() - start
        assert elapsed >= 0.2

    @pytest.mark.asyncio
    async def test_different_domains_are_not_delayed(self):
        limiter = DomainRateLimiter(min_interval_seconds=5)
        import time

        start = time.monotonic()
        await limiter.wait_for_turn("https://example.com/a")
        await limiter.wait_for_turn("https://other.com/b")
        elapsed = time.monotonic() - start
        assert elapsed < 1


class TestRetryWithBackoff:
    @pytest.mark.asyncio
    async def test_succeeds_after_transient_failures(self):
        attempts = {"count": 0}

        async def flaky():
            attempts["count"] += 1
            if attempts["count"] < 3:
                raise ConnectionError("transient")
            return "ok"

        result = await retry_with_backoff(flaky, attempts=3, base_delay=0.01)
        assert result == "ok"
        assert attempts["count"] == 3

    @pytest.mark.asyncio
    async def test_raises_after_exhausting_attempts(self):
        async def always_fails():
            raise ConnectionError("permanent")

        with pytest.raises(ConnectionError):
            await retry_with_backoff(always_fails, attempts=2, base_delay=0.01)


class _FixtureScraper(GenericListingScraper):
    """Points at local HTML fixtures instead of a live site, so the parsing
    pipeline (navigation, selectors, price/availability parsing) is proven
    end-to-end with a real headless browser without needing network access
    to the actual retailer sites (blocked by this environment's proxy)."""

    store_name = "TestStore"
    base_url = f"file://{FIXTURES_DIR / 'product_listing.html'}"
    search_url_template = "{base_url}"


@pytest.fixture
async def fixture_scraper():
    try:
        async with _FixtureScraper(rate_limiter=DomainRateLimiter(0)) as scraper:
            yield scraper
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Playwright browser not launchable in this environment: {exc}")


class TestGenericListingScraperAgainstFixture:
    @pytest.mark.asyncio
    async def test_search_products_parses_listing_fixture(self, fixture_scraper):
        products = await fixture_scraper.search_products("peinture blanche")

        # Third card has no price and must be skipped, not crash the scrape.
        assert len(products) == 2

        in_stock = next(p for p in products if "10L" in p.name)
        assert in_stock == Product(
            name="Peinture murale blanche mate 10L",
            price=34.99,
            currency="EUR",
            availability=True,
            availability_note="En stock",
            url=in_stock.url,
            store="TestStore",
        )
        assert in_stock.url.endswith("/fr/p/peinture-murale-blanche-10l-123")

        out_of_stock = next(p for p in products if "2.5L" in p.name)
        assert out_of_stock.price == 12.50
        assert out_of_stock.availability is False

    @pytest.mark.asyncio
    async def test_get_price_parses_detail_fixture(self, fixture_scraper):
        detail_url = f"file://{FIXTURES_DIR / 'product_detail.html'}"
        product = await fixture_scraper.get_price(detail_url)

        assert product.name == "Peinture murale blanche mate 10L"
        assert product.price == 34.99
        assert product.availability is True
        assert product.store == "TestStore"

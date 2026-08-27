"""Shared scraping infrastructure: rate limiting, retry, and the browser
lifecycle every store scraper needs. Concrete scrapers only implement
search_products()/get_price() and the CSS selectors for their site.
"""

from __future__ import annotations

import asyncio
import logging
import time
from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import TypeVar
from urllib.parse import urlparse

from playwright.async_api import Browser, Page, async_playwright

from app.core.config import settings

logger = logging.getLogger(__name__)

T = TypeVar("T")


@dataclass
class Product:
    name: str
    price: float
    currency: str
    availability: bool
    url: str
    store: str
    availability_note: str | None = None
    ean: str | None = None


class DomainRateLimiter:
    """Enforces at least `min_interval_seconds` between requests to the same
    domain, as required by the spec (1 request / 2-3s / domain) so scrapers
    don't hammer a retailer's site."""

    def __init__(self, min_interval_seconds: float | None = None) -> None:
        self._min_interval = min_interval_seconds or settings.SCRAPER_MIN_DELAY_SECONDS
        self._last_request_at: dict[str, float] = {}
        self._lock = asyncio.Lock()

    async def wait_for_turn(self, url: str) -> None:
        domain = urlparse(url).netloc
        async with self._lock:
            last = self._last_request_at.get(domain)
            now = time.monotonic()
            if last is not None:
                elapsed = now - last
                if elapsed < self._min_interval:
                    await asyncio.sleep(self._min_interval - elapsed)
            self._last_request_at[domain] = time.monotonic()


async def retry_with_backoff(
    fn: Callable[[], Awaitable[T]], *, attempts: int = 3, base_delay: float = 1.0
) -> T:
    last_exc: Exception | None = None
    for attempt in range(attempts):
        try:
            return await fn()
        except Exception as exc:  # noqa: BLE001 - a scrape failure must never crash the caller
            last_exc = exc
            logger.warning("Scrape attempt %s/%s failed: %s", attempt + 1, attempts, exc)
            if attempt < attempts - 1:
                await asyncio.sleep(base_delay * (2**attempt))
    assert last_exc is not None
    raise last_exc


class BaseScraper(ABC):
    """Use as an async context manager: `async with MyScraper() as scraper:
    await scraper.search_products("peinture blanche")`."""

    store_name: str
    base_url: str

    def __init__(
        self,
        rate_limiter: DomainRateLimiter | None = None,
        executable_path: str | None = None,
    ) -> None:
        self._rate_limiter = rate_limiter or DomainRateLimiter()
        self._executable_path = executable_path or settings.PLAYWRIGHT_EXECUTABLE_PATH
        self._playwright = None
        self._browser: Browser | None = None

    async def __aenter__(self) -> BaseScraper:
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            executable_path=self._executable_path, headless=True
        )
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        if self._browser is not None:
            await self._browser.close()
        if self._playwright is not None:
            await self._playwright.stop()

    async def _new_page(self) -> Page:
        if self._browser is None:
            raise RuntimeError("Scraper must be used as an async context manager")
        context = await self._browser.new_context()
        return await context.new_page()

    async def _navigate(self, page: Page, url: str) -> None:
        await self._rate_limiter.wait_for_turn(url)

        async def _do() -> None:
            await page.goto(url, wait_until="domcontentloaded", timeout=15000)

        await retry_with_backoff(_do)

    @abstractmethod
    async def search_products(self, query: str, region: str | None = None) -> list[Product]:
        """Search the store for `query`, returning publicly listed products
        (name, price, availability, URL) — no personal data is collected."""

    @abstractmethod
    async def get_price(self, url: str) -> Product:
        """Fetch the current price/availability for a specific product page."""

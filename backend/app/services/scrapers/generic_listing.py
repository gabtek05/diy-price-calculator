"""Shared parsing logic for a standard "product card grid" listing page —
the layout most Belgian DIY retailers use. Concrete store scrapers
(brico.py, hubo.py) subclass this and only need to set base_url, the
search URL template, and CSS selectors.

IMPORTANT: this dev/build environment's network policy blocks the target
retailer sites (brico.be, hubo.be — confirmed via a direct connectivity
check, not assumed), so the selectors below are best-effort defaults
based on common e-commerce listing markup, NOT verified against the live
DOM. They will very likely need adjusting once run against the real
site. The parsing logic (price formats, rate limiting, retry) is tested
against a local HTML fixture in tests/fixtures/, which does not have
this limitation.
"""

from __future__ import annotations

import re
from urllib.parse import quote_plus, urljoin

from app.services.scrapers.base import BaseScraper, Product

_PRICE_RE = re.compile(r"(\d+(?:[.,]\d+)?)")


def parse_price(text: str) -> float | None:
    """Parse a European-formatted price string ("12,99 €", "€12.99") into a
    float. Assumes a comma decimal separator when the text has one (the
    Belgian/French convention), otherwise a dot."""
    match = _PRICE_RE.search(text)
    if match is None:
        return None
    raw = match.group(1)
    if "," in raw:
        raw = raw.replace(",", ".")
    try:
        return float(raw)
    except ValueError:
        return None


def infer_availability(text: str | None) -> bool:
    if text is None:
        return True
    lowered = text.lower()
    out_of_stock_terms = ("rupture", "épuisé", "indisponible", "out of stock")
    return not any(term in lowered for term in out_of_stock_terms)


class GenericListingScraper(BaseScraper):
    search_url_template: str = "{base_url}/search?q={query}"

    product_card_selector: str = ".product-tile"
    card_name_selector: str = ".product-tile__name"
    card_price_selector: str = ".product-tile__price"
    card_link_selector: str = "a.product-tile__link"
    card_availability_selector: str = ".product-tile__availability"

    detail_name_selector: str = "h1"
    detail_price_selector: str = ".product-price"
    detail_availability_selector: str = ".product-availability"

    async def search_products(self, query: str, region: str | None = None) -> list[Product]:
        page = await self._new_page()
        try:
            url = self.search_url_template.format(base_url=self.base_url, query=quote_plus(query))
            await self._navigate(page, url)

            products: list[Product] = []
            for card in await page.query_selector_all(self.product_card_selector):
                name_el = await card.query_selector(self.card_name_selector)
                price_el = await card.query_selector(self.card_price_selector)
                link_el = await card.query_selector(self.card_link_selector)
                if name_el is None or price_el is None or link_el is None:
                    continue

                href = await link_el.get_attribute("href")
                price = parse_price(await price_el.inner_text())
                if not href or price is None:
                    continue

                availability_el = await card.query_selector(self.card_availability_selector)
                availability_text = (
                    (await availability_el.inner_text()).strip() if availability_el else None
                )

                products.append(
                    Product(
                        name=(await name_el.inner_text()).strip(),
                        price=price,
                        currency="EUR",
                        availability=infer_availability(availability_text),
                        availability_note=availability_text,
                        url=urljoin(self.base_url, href),
                        store=self.store_name,
                    )
                )
            return products
        finally:
            await page.close()

    async def get_price(self, url: str) -> Product:
        page = await self._new_page()
        try:
            await self._navigate(page, url)

            name_el = await page.query_selector(self.detail_name_selector)
            price_el = await page.query_selector(self.detail_price_selector)
            if name_el is None or price_el is None:
                raise ValueError(f"Could not find product name/price on {url}")

            price = parse_price(await price_el.inner_text())
            if price is None:
                raise ValueError(f"Could not parse price on {url}")

            availability_el = await page.query_selector(self.detail_availability_selector)
            availability_text = (
                (await availability_el.inner_text()).strip() if availability_el else None
            )

            return Product(
                name=(await name_el.inner_text()).strip(),
                price=price,
                currency="EUR",
                availability=infer_availability(availability_text),
                availability_note=availability_text,
                url=url,
                store=self.store_name,
            )
        finally:
            await page.close()

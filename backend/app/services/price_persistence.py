from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.price import Price
from app.db.models.product import Product as ProductRow
from app.db.models.store import Store
from app.services.scrapers.base import Product as ScrapedProduct


def persist_scraped_products(db: Session, store: Store, products: list[ScrapedProduct]) -> int:
    """Upsert a Product row per scraped listing (matched by store_id + url,
    the natural identity for "this product page at this store") and append
    a new Price row for each — prices are append-only so history is kept.
    Returns the number of prices recorded."""
    count = 0
    for scraped in products:
        product = db.scalar(
            select(ProductRow).where(ProductRow.store_id == store.id, ProductRow.url == scraped.url)
        )
        if product is None:
            product = ProductRow(
                store_id=store.id, name=scraped.name, url=scraped.url, ean=scraped.ean
            )
            db.add(product)
            db.flush()
        else:
            product.name = scraped.name

        db.add(
            Price(
                product_id=product.id,
                price=scraped.price,
                currency=scraped.currency,
                availability=scraped.availability,
                availability_note=scraped.availability_note,
                url=scraped.url,
                scraped_at=datetime.now(UTC),
            )
        )
        count += 1

    db.commit()
    return count

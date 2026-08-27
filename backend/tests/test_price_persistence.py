from sqlalchemy import select

from app.db.models.price import Price
from app.db.models.product import Product as ProductRow
from app.db.models.store import Store
from app.services.price_persistence import persist_scraped_products
from app.services.scrapers.base import Product as ScrapedProduct


def _get_brico(db_session):
    return db_session.scalar(select(Store).where(Store.name == "Brico"))


def test_persist_new_products_creates_product_and_price(db_session):
    store = _get_brico(db_session)
    scraped = [
        ScrapedProduct(
            name="Peinture murale blanche 10L",
            price=34.99,
            currency="EUR",
            availability=True,
            url="https://www.brico.be/fr/p/peinture-1",
            store="Brico",
        )
    ]

    count = persist_scraped_products(db_session, store, scraped)
    assert count == 1

    product = db_session.scalar(
        select(ProductRow).where(ProductRow.store_id == store.id, ProductRow.url == scraped[0].url)
    )
    assert product is not None
    assert product.name == "Peinture murale blanche 10L"

    prices = list(db_session.scalars(select(Price).where(Price.product_id == product.id)))
    assert len(prices) == 1
    assert float(prices[0].price) == 34.99


def test_persist_same_url_twice_updates_product_and_appends_price_history(db_session):
    store = _get_brico(db_session)
    url = "https://www.brico.be/fr/p/peinture-2"

    persist_scraped_products(
        db_session,
        store,
        [
            ScrapedProduct(
                name="Peinture",
                price=30.0,
                currency="EUR",
                availability=True,
                url=url,
                store="Brico",
            )
        ],
    )
    persist_scraped_products(
        db_session,
        store,
        [
            ScrapedProduct(
                name="Peinture (nouveau nom)",
                price=27.5,
                currency="EUR",
                availability=False,
                availability_note="Rupture de stock",
                url=url,
                store="Brico",
            )
        ],
    )

    products = list(
        db_session.scalars(
            select(ProductRow).where(ProductRow.store_id == store.id, ProductRow.url == url)
        )
    )
    assert len(products) == 1  # no duplicate product row
    assert products[0].name == "Peinture (nouveau nom)"

    prices = list(
        db_session.scalars(
            select(Price).where(Price.product_id == products[0].id).order_by(Price.scraped_at)
        )
    )
    assert len(prices) == 2  # price history is append-only
    assert [float(p.price) for p in prices] == [30.0, 27.5]
    assert prices[-1].availability is False

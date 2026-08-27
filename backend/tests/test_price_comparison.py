import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.db.models.price import Price
from app.db.models.product import Product
from app.db.models.store import Store

PEINTURE_PARAMS = {"length_m": 5, "width_m": 4, "height_m": 2.5, "num_coats": 2}


def _register_and_get_headers(client) -> dict[str, str]:
    email = f"user-{uuid.uuid4().hex[:12]}@example.com"
    response = client.post(
        "/api/v1/auth/register", json={"email": email, "password": "supersecret"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _add_price(db_session, store: Store, name: str, url: str, price: float, *, minutes_ago=0):
    product = db_session.scalar(
        select(Product).where(Product.store_id == store.id, Product.url == url)
    )
    if product is None:
        product = Product(store_id=store.id, name=name, url=url)
        db_session.add(product)
        db_session.flush()
    db_session.add(
        Price(
            product_id=product.id,
            price=price,
            currency="EUR",
            availability=True,
            url=url,
            scraped_at=datetime.now(UTC) - timedelta(minutes=minutes_ago),
        )
    )
    db_session.commit()
    return product


def test_price_comparison_with_no_scraped_data_returns_empty_options(client):
    headers = _register_and_get_headers(client)
    project = client.post(
        "/api/v1/projects",
        headers=headers,
        json={"type": "peinture", "name": "Salon", "params": PEINTURE_PARAMS},
    ).json()

    response = client.get(f"/api/v1/projects/{project['id']}/price-comparison", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert all(m["options"] == [] for m in body["materials"])
    assert body["cheapest_mixed_total"] is None
    assert body["same_store_scenarios"] == []
    assert body["best_same_store"] is None


def test_price_comparison_matches_products_by_keyword_and_picks_cheapest(client, db_session):
    headers = _register_and_get_headers(client)
    project = client.post(
        "/api/v1/projects",
        headers=headers,
        json={"type": "peinture", "name": "Salon", "params": PEINTURE_PARAMS},
    ).json()

    brico = db_session.scalar(select(Store).where(Store.name == "Brico"))
    hubo = db_session.scalar(select(Store).where(Store.name == "Hubo"))

    unique = uuid.uuid4().hex[:8]
    _add_price(
        db_session, brico, "Peinture murale blanche 10L", f"https://brico.be/p/{unique}-1", 32.0
    )
    _add_price(
        db_session, hubo, "Peinture blanche mate 10L", f"https://hubo.be/p/{unique}-2", 28.0
    )
    # An unrelated product must not match "Peinture".
    _add_price(
        db_session, brico, "Carrelage sol gris 60x60", f"https://brico.be/p/{unique}-3", 15.0
    )

    response = client.get(f"/api/v1/projects/{project['id']}/price-comparison", headers=headers)
    assert response.status_code == 200
    body = response.json()

    peinture = next(m for m in body["materials"] if m["material_name"] == "Peinture")
    assert len(peinture["options"]) == 2
    assert peinture["options"][0]["store_name"] == "Hubo"  # cheapest first
    assert peinture["options"][0]["unit_price"] == 28.0
    assert peinture["options"][0]["total_price"] == 28.0 * peinture["quantity"]

    sous_couche = next(m for m in body["materials"] if m["material_name"] == "Sous-couche")
    assert sous_couche["options"] == []  # no matching product scraped for this one


def test_price_comparison_same_store_scenario_requires_full_coverage(client, db_session):
    headers = _register_and_get_headers(client)
    project = client.post(
        "/api/v1/projects",
        headers=headers,
        json={"type": "peinture", "name": "Chambre", "params": PEINTURE_PARAMS},
    ).json()

    brico = db_session.scalar(select(Store).where(Store.name == "Brico"))
    unique = uuid.uuid4().hex[:8]
    # Brico has every material this project needs.
    _add_price(db_session, brico, "Peinture blanche 10L", f"https://brico.be/p/{unique}-a", 30.0)
    _add_price(db_session, brico, "Sous-couche 5L", f"https://brico.be/p/{unique}-b", 20.0)
    _add_price(db_session, brico, "Rouleau laqueur", f"https://brico.be/p/{unique}-c", 8.0)
    _add_price(db_session, brico, "Pinceau plat", f"https://brico.be/p/{unique}-d", 4.0)
    _add_price(
        db_session, brico, "Bâche de protection plastique", f"https://brico.be/p/{unique}-e", 3.0
    )

    response = client.get(f"/api/v1/projects/{project['id']}/price-comparison", headers=headers)
    body = response.json()

    assert body["best_same_store"] is not None
    assert body["best_same_store"]["store_name"] == "Brico"
    assert body["best_same_store"]["covers_all_materials"] is True
    # The cheapest-mixing-stores total can never exceed any single complete
    # store's total (it's a per-material minimum over the same or a larger
    # set of options) — other tests in this module may add cheaper
    # cross-store options for the same material names (product matching is
    # deliberately global, not scoped per test), so this can't assert exact
    # equality without being flaky depending on test order.
    assert body["cheapest_mixed_total"] <= body["best_same_store"]["total_price"]


def test_price_comparison_requires_auth(client):
    response = client.get("/api/v1/projects/00000000-0000-0000-0000-000000000000/price-comparison")
    assert response.status_code == 401


def test_price_comparison_scoped_to_owner(client):
    headers_a = _register_and_get_headers(client)
    headers_b = _register_and_get_headers(client)
    project = client.post(
        "/api/v1/projects",
        headers=headers_a,
        json={"type": "peinture", "name": "Salon", "params": PEINTURE_PARAMS},
    ).json()

    response = client.get(
        f"/api/v1/projects/{project['id']}/price-comparison", headers=headers_b
    )
    assert response.status_code == 404

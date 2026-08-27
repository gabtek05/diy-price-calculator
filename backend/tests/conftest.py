import os

# Point the app at a dedicated test database before any app module is
# imported, since app.db.session builds its engine at import time from
# app.core.config.settings.
os.environ.setdefault(
    "DATABASE_URL", "postgresql+psycopg://diy:diy@localhost:5432/diy_price_calculator_test"
)
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.api.deps import get_db  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.seed import seed_material_templates, seed_stores  # noqa: E402
from app.db.session import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _database_schema():
    Base.metadata.create_all(bind=engine)
    seed_session = SessionLocal()
    try:
        seed_material_templates(seed_session)
        seed_stores(seed_session)
    finally:
        seed_session.close()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    def _get_db_override():
        yield db_session

    app.dependency_overrides[get_db] = _get_db_override
    yield TestClient(app)
    app.dependency_overrides.clear()

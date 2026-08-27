import uuid

import pytest

from app.core.config import settings


def _register_and_get_headers(client, email: str | None = None) -> dict[str, str]:
    email = email or f"user-{uuid.uuid4().hex[:12]}@example.com"
    response = client.post(
        "/api/v1/auth/register", json={"email": email, "password": "supersecret"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_scrape_requires_auth(client):
    response = client.post("/api/v1/admin/scrape/brico")
    assert response.status_code == 401


def test_scrape_requires_admin(client):
    headers = _register_and_get_headers(client)
    response = client.post("/api/v1/admin/scrape/brico", headers=headers)
    assert response.status_code == 403


def test_scrape_unknown_store_returns_404_for_admin(client, monkeypatch):
    email = f"admin-{uuid.uuid4().hex[:12]}@example.com"
    monkeypatch.setattr(settings, "ADMIN_EMAILS", [email])
    headers = _register_and_get_headers(client, email)

    response = client.post("/api/v1/admin/scrape/does-not-exist", headers=headers)
    assert response.status_code == 404


def test_scrape_enqueues_job_for_admin(client, monkeypatch):
    email = f"admin-{uuid.uuid4().hex[:12]}@example.com"
    monkeypatch.setattr(settings, "ADMIN_EMAILS", [email])
    headers = _register_and_get_headers(client, email)

    try:
        response = client.post("/api/v1/admin/scrape/brico", headers=headers)
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Redis not reachable in this environment: {exc}")

    assert response.status_code == 202
    body = response.json()
    assert body["store"] == "brico"
    assert body["job_id"]

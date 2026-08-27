import uuid


def _unique_email() -> str:
    return f"user-{uuid.uuid4().hex[:12]}@example.com"


def test_register_returns_token(client):
    email = _unique_email()
    response = client.post(
        "/api/v1/auth/register", json={"email": email, "password": "supersecret"}
    )
    assert response.status_code == 201
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_register_duplicate_email_rejected(client):
    email = _unique_email()
    payload = {"email": email, "password": "supersecret"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 409


def test_login_with_correct_password(client):
    email = _unique_email()
    client.post("/api/v1/auth/register", json={"email": email, "password": "supersecret"})
    response = client.post("/api/v1/auth/login", json={"email": email, "password": "supersecret"})
    assert response.status_code == 200
    assert response.json()["access_token"]


def test_login_with_wrong_password_rejected(client):
    email = _unique_email()
    client.post("/api/v1/auth/register", json={"email": email, "password": "supersecret"})
    response = client.post(
        "/api/v1/auth/login", json={"email": email, "password": "wrong-password"}
    )
    assert response.status_code == 401


def test_me_requires_token(client):
    assert client.get("/api/v1/users/me").status_code == 401


def test_me_returns_current_user(client):
    email = _unique_email()
    register_response = client.post(
        "/api/v1/auth/register", json={"email": email, "password": "supersecret"}
    )
    token = register_response.json()["access_token"]

    response = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == email

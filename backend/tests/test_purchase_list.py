import uuid

PEINTURE_PARAMS = {"length_m": 5, "width_m": 4, "height_m": 2.5}


def _register_and_get_headers(client) -> dict[str, str]:
    email = f"user-{uuid.uuid4().hex[:12]}@example.com"
    response = client.post(
        "/api/v1/auth/register", json={"email": email, "password": "supersecret"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _create_peinture_project(client, headers):
    return client.post(
        "/api/v1/projects",
        headers=headers,
        json={"type": "peinture", "name": "Salon", "params": PEINTURE_PARAMS},
    ).json()


def test_mark_material_as_purchased(client):
    headers = _register_and_get_headers(client)
    project = _create_peinture_project(client, headers)
    material = project["materials"][0]

    response = client.patch(
        f"/api/v1/projects/{project['id']}/materials/{material['id']}",
        headers=headers,
        json={"is_purchased": True},
    )
    assert response.status_code == 200
    assert response.json()["is_purchased"] is True

    refreshed = client.get(f"/api/v1/projects/{project['id']}", headers=headers).json()
    updated = next(m for m in refreshed["materials"] if m["id"] == material["id"])
    assert updated["is_purchased"] is True


def test_add_user_note_to_material(client):
    headers = _register_and_get_headers(client)
    project = _create_peinture_project(client, headers)
    material = project["materials"][0]

    response = client.patch(
        f"/api/v1/projects/{project['id']}/materials/{material['id']}",
        headers=headers,
        json={"user_notes": "Acheté chez Brico"},
    )
    assert response.status_code == 200
    assert response.json()["user_notes"] == "Acheté chez Brico"
    # calculation_notes (system-generated) must be untouched
    assert response.json()["calculation_notes"] == material["calculation_notes"]


def test_material_update_unknown_material_id_returns_404(client):
    headers = _register_and_get_headers(client)
    project = _create_peinture_project(client, headers)

    response = client.patch(
        f"/api/v1/projects/{project['id']}/materials/00000000-0000-0000-0000-000000000000",
        headers=headers,
        json={"is_purchased": True},
    )
    assert response.status_code == 404


def test_material_update_scoped_to_owner(client):
    headers_a = _register_and_get_headers(client)
    headers_b = _register_and_get_headers(client)
    project = _create_peinture_project(client, headers_a)
    material = project["materials"][0]

    response = client.patch(
        f"/api/v1/projects/{project['id']}/materials/{material['id']}",
        headers=headers_b,
        json={"is_purchased": True},
    )
    assert response.status_code == 404


def test_purchased_state_survives_recalculate(client):
    headers = _register_and_get_headers(client)
    project = _create_peinture_project(client, headers)
    material = next(m for m in project["materials"] if m["name"] == "Rouleau")

    client.patch(
        f"/api/v1/projects/{project['id']}/materials/{material['id']}",
        headers=headers,
        json={"is_purchased": True, "user_notes": "2 rouleaux au stock"},
    )
    client.patch(
        f"/api/v1/projects/{project['id']}",
        headers=headers,
        json={"params": {"length_m": 6, "width_m": 5, "height_m": 2.5}},
    )
    recalculated = client.post(
        f"/api/v1/projects/{project['id']}/recalculate", headers=headers
    ).json()

    roller = next(m for m in recalculated["materials"] if m["name"] == "Rouleau")
    assert roller["is_purchased"] is True
    assert roller["user_notes"] == "2 rouleaux au stock"


def test_export_pdf_returns_valid_pdf(client):
    headers = _register_and_get_headers(client)
    project = _create_peinture_project(client, headers)

    response = client.get(f"/api/v1/projects/{project['id']}/export.pdf", headers=headers)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content[:4] == b"%PDF"
    assert len(response.content) > 500


def test_export_pdf_scoped_to_owner(client):
    headers_a = _register_and_get_headers(client)
    headers_b = _register_and_get_headers(client)
    project = _create_peinture_project(client, headers_a)

    response = client.get(f"/api/v1/projects/{project['id']}/export.pdf", headers=headers_b)
    assert response.status_code == 404


def test_export_pdf_requires_auth(client):
    headers = _register_and_get_headers(client)
    project = _create_peinture_project(client, headers)

    response = client.get(f"/api/v1/projects/{project['id']}/export.pdf")
    assert response.status_code == 401

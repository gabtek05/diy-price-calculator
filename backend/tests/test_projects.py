import uuid

PEINTURE_PARAMS = {"length_m": 5, "width_m": 4, "height_m": 2.5}
CARRELAGE_PARAMS = {"floor_surface_m2": 6, "wall_surface_m2": 4}


def _register_and_get_headers(client) -> dict[str, str]:
    email = f"user-{uuid.uuid4().hex[:12]}@example.com"
    response = client.post(
        "/api/v1/auth/register", json={"email": email, "password": "supersecret"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_and_list_project(client):
    headers = _register_and_get_headers(client)

    create_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "type": "peinture",
            "name": "Salon",
            "location_postal_code": "1000",
            "params": PEINTURE_PARAMS,
        },
    )
    assert create_response.status_code == 201
    project = create_response.json()
    assert project["name"] == "Salon"
    assert project["type"] == "peinture"

    list_response = client.get("/api/v1/projects", headers=headers)
    assert list_response.status_code == 200
    assert [p["id"] for p in list_response.json()] == [project["id"]]


def test_project_list_is_scoped_to_owner(client):
    headers_a = _register_and_get_headers(client)
    headers_b = _register_and_get_headers(client)

    client.post(
        "/api/v1/projects",
        headers=headers_a,
        json={"type": "carrelage", "name": "SDB A", "params": CARRELAGE_PARAMS},
    )

    response_b = client.get("/api/v1/projects", headers=headers_b)
    assert response_b.status_code == 200
    assert response_b.json() == []


def test_get_project_not_found_for_other_user(client):
    headers_a = _register_and_get_headers(client)
    headers_b = _register_and_get_headers(client)

    created = client.post(
        "/api/v1/projects",
        headers=headers_a,
        json={"type": "carrelage", "name": "SDB A", "params": CARRELAGE_PARAMS},
    ).json()

    response = client.get(f"/api/v1/projects/{created['id']}", headers=headers_b)
    assert response.status_code == 404


def test_update_and_delete_project(client):
    headers = _register_and_get_headers(client)

    created = client.post(
        "/api/v1/projects",
        headers=headers,
        json={"type": "peinture", "name": "Chambre", "params": PEINTURE_PARAMS},
    ).json()

    update_response = client.patch(
        f"/api/v1/projects/{created['id']}", headers=headers, json={"name": "Chambre 2"}
    )
    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Chambre 2"

    delete_response = client.delete(f"/api/v1/projects/{created['id']}", headers=headers)
    assert delete_response.status_code == 204

    get_response = client.get(f"/api/v1/projects/{created['id']}", headers=headers)
    assert get_response.status_code == 404


def test_projects_require_auth(client):
    assert client.get("/api/v1/projects").status_code == 401
    create_response = client.post(
        "/api/v1/projects", json={"type": "peinture", "name": "x", "params": {}}
    )
    assert create_response.status_code == 401

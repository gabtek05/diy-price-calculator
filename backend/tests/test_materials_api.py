import uuid

from app.services.calculators.base import MaterialLine


def _register_and_get_headers(client) -> dict[str, str]:
    email = f"user-{uuid.uuid4().hex[:12]}@example.com"
    response = client.post(
        "/api/v1/auth/register", json={"email": email, "password": "supersecret"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_peinture_project_computes_materials(client):
    headers = _register_and_get_headers(client)

    response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "type": "peinture",
            "name": "Salon",
            "params": {"length_m": 5, "width_m": 4, "height_m": 2.5, "num_coats": 2},
        },
    )
    assert response.status_code == 201
    body = response.json()
    material_names = {m["name"] for m in body["materials"]}
    assert material_names == {
        "Peinture",
        "Sous-couche",
        "Rouleau",
        "Pinceau",
        "Bâche de protection",
    }
    for material in body["materials"]:
        assert material["quantity"] > 0
        assert material["category"] in {"finitions", "outillage"}


def test_create_carrelage_project_computes_materials(client):
    headers = _register_and_get_headers(client)

    response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "type": "carrelage",
            "name": "Salle de bain",
            "params": {"floor_surface_m2": 6, "wall_surface_m2": 10, "needs_leveling": True},
        },
    )
    assert response.status_code == 201
    body = response.json()
    material_names = {m["name"] for m in body["materials"]}
    assert material_names == {
        "Carrelage",
        "Colle à carrelage",
        "Joint de carrelage",
        "Natte d'étanchéité",
        "Ragréage",
    }


def test_create_project_with_invalid_params_returns_422(client):
    headers = _register_and_get_headers(client)

    response = client.post(
        "/api/v1/projects",
        headers=headers,
        # missing required length_m/width_m for peinture
        json={"type": "peinture", "name": "Salon", "params": {}},
    )
    assert response.status_code == 422


def test_create_project_with_unseeded_template_name_returns_500(client, monkeypatch):
    # Simulates a calculator referencing a material name that isn't in
    # app/db/seed.py's catalogue -- a server misconfiguration the caller
    # can't fix, which must surface as a clear 500 rather than a silent
    # partial shopping list.
    import app.api.routes.projects as projects_module

    monkeypatch.setattr(
        projects_module,
        "calculate_materials",
        lambda project_type, params: [MaterialLine("Not A Real Material", 1, "pièce")],
    )

    headers = _register_and_get_headers(client)
    response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "type": "peinture",
            "name": "Salon",
            "params": {"length_m": 5, "width_m": 4, "height_m": 2.5},
        },
    )
    assert response.status_code == 500


def test_create_project_with_unsupported_type_returns_422(client):
    headers = _register_and_get_headers(client)

    response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={"type": "parquet", "name": "Chambre", "params": {}},
    )
    assert response.status_code == 422


def test_recalculate_project_after_param_change(client):
    headers = _register_and_get_headers(client)

    created = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "type": "peinture",
            "name": "Salon",
            "params": {"length_m": 4, "width_m": 4, "height_m": 2.5},
        },
    ).json()
    original_paint = next(m for m in created["materials"] if m["name"] == "Peinture")

    client.patch(
        f"/api/v1/projects/{created['id']}",
        headers=headers,
        json={"params": {"length_m": 8, "width_m": 8, "height_m": 2.5}},
    )
    recalculated = client.post(
        f"/api/v1/projects/{created['id']}/recalculate", headers=headers
    )
    assert recalculated.status_code == 200
    new_paint = next(m for m in recalculated.json()["materials"] if m["name"] == "Peinture")
    assert new_paint["quantity"] > original_paint["quantity"]


def test_list_material_templates_filtered_by_type(client):
    response = client.get("/api/v1/material-templates", params={"project_type": "carrelage"})
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 5
    assert all(t["project_type"] == "carrelage" for t in body)


def test_list_material_templates_unfiltered_returns_all(client):
    response = client.get("/api/v1/material-templates")
    assert response.status_code == 200
    assert len(response.json()) == 10

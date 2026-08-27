"""Idempotent seed data for reference tables (material_templates).

Run after migrating: `python -m app.db.seed`. The calculators in
services/calculators/ produce MaterialLine(template_name=...) values that
are matched to these rows by (project_type, name) — the names here must
stay in sync with the calculator modules.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.material_template import MaterialTemplate
from app.db.models.project_type import ProjectType
from app.db.models.store import Store
from app.db.session import SessionLocal

STORES: list[dict] = [
    {"name": "Brico", "country": "BE", "website_base_url": "https://www.brico.be"},
    {"name": "Hubo", "country": "BE", "website_base_url": "https://www.hubo.be"},
]

MATERIAL_TEMPLATES: list[dict] = [
    # Peinture
    {
        "project_type": ProjectType.PEINTURE,
        "name": "Peinture",
        "category": "finitions",
        "unit": "L",
        "calculation_formula": {
            "description": "surface_totale / 10 m²/L * nb_couches, arrondi aux pots de 10L/5L/2.5L"
        },
    },
    {
        "project_type": ProjectType.PEINTURE,
        "name": "Sous-couche",
        "category": "finitions",
        "unit": "L",
        "calculation_formula": {
            "description": "surface_totale / 12 m²/L, arrondi aux pots de 10L/5L/2.5L"
        },
    },
    {
        "project_type": ProjectType.PEINTURE,
        "name": "Rouleau",
        "category": "outillage",
        "unit": "pièce",
        "calculation_formula": {"description": "1 par 40 m², minimum 1"},
    },
    {
        "project_type": ProjectType.PEINTURE,
        "name": "Pinceau",
        "category": "outillage",
        "unit": "pièce",
        "calculation_formula": {"description": "1 fixe (finitions/angles)"},
    },
    {
        "project_type": ProjectType.PEINTURE,
        "name": "Bâche de protection",
        "category": "outillage",
        "unit": "pièce",
        "calculation_formula": {"description": "1 par 20 m² de surface au sol, minimum 1"},
    },
    # Carrelage
    {
        "project_type": ProjectType.CARRELAGE,
        "name": "Carrelage",
        "category": "finitions",
        "unit": "boîte",
        "calculation_formula": {
            "description": "(surface_sol + surface_murs) * (1 + perte 10%/15%), arrondi aux boîtes"
        },
    },
    {
        "project_type": ProjectType.CARRELAGE,
        "name": "Colle à carrelage",
        "category": "second_oeuvre",
        "unit": "sac (25kg)",
        "calculation_formula": {"description": "surface totale * 5 kg/m², sacs de 25kg"},
    },
    {
        "project_type": ProjectType.CARRELAGE,
        "name": "Joint de carrelage",
        "category": "finitions",
        "unit": "sac (5kg)",
        "calculation_formula": {"description": "surface totale * 0.5 kg/m², sacs de 5kg"},
    },
    {
        "project_type": ProjectType.CARRELAGE,
        "name": "Natte d'étanchéité",
        "category": "second_oeuvre",
        "unit": "rouleau",
        "calculation_formula": {
            "description": "surface totale, rouleaux de 15 m² (si surface murs > 0)"
        },
    },
    {
        "project_type": ProjectType.CARRELAGE,
        "name": "Ragréage",
        "category": "second_oeuvre",
        "unit": "sac (25kg)",
        "calculation_formula": {
            "description": "surface_sol * 4.5 kg/m², sacs de 25kg (si ragréage nécessaire)"
        },
    },
]


def seed_material_templates(db: Session) -> None:
    for entry in MATERIAL_TEMPLATES:
        exists = db.scalar(
            select(MaterialTemplate).where(
                MaterialTemplate.project_type == entry["project_type"],
                MaterialTemplate.name == entry["name"],
            )
        )
        if exists is None:
            db.add(MaterialTemplate(**entry))
    db.commit()


def seed_stores(db: Session) -> None:
    for entry in STORES:
        exists = db.scalar(select(Store).where(Store.name == entry["name"]))
        if exists is None:
            db.add(Store(**entry))
    db.commit()


if __name__ == "__main__":
    session = SessionLocal()
    try:
        seed_material_templates(session)
        seed_stores(session)
        print(f"Seeded {len(MATERIAL_TEMPLATES)} material templates and {len(STORES)} stores.")
    finally:
        session.close()

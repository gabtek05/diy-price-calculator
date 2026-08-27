import re
import unicodedata
import uuid

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user, get_db
from app.db.models.material_template import MaterialTemplate
from app.db.models.project import Project
from app.db.models.project_material import ProjectMaterial
from app.db.models.user import User
from app.schemas.material import ProjectMaterialRead, ProjectMaterialUpdate
from app.schemas.price_comparison import PriceComparisonResult
from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate, ProjectWithMaterials
from app.services.calculators import UnsupportedProjectType, calculate_materials
from app.services.pdf_export import generate_shopping_list_pdf
from app.services.price_comparison import compare_prices_for_project

router = APIRouter(prefix="/projects", tags=["projects"])


def _get_owned_project(project_id: uuid.UUID, current_user: User, db: Session) -> Project:
    stmt = (
        select(Project)
        .where(Project.id == project_id)
        .options(selectinload(Project.materials).selectinload(ProjectMaterial.material_template))
    )
    project = db.scalar(stmt)
    if project is None or project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


def _to_material_read(pm: ProjectMaterial) -> ProjectMaterialRead:
    return ProjectMaterialRead(
        id=pm.id,
        material_template_id=pm.material_template_id,
        name=pm.material_template.name,
        category=pm.material_template.category,
        quantity=float(pm.quantity),
        unit=pm.unit,
        calculation_notes=pm.calculation_notes,
        user_notes=pm.user_notes,
        is_purchased=pm.is_purchased,
    )


def _to_project_with_materials(project: Project) -> ProjectWithMaterials:
    materials = [_to_material_read(pm) for pm in project.materials]
    return ProjectWithMaterials(
        **ProjectRead.model_validate(project).model_dump(), materials=materials
    )


def _compute_and_persist_materials(project: Project, db: Session) -> None:
    """(Re)compute the shopping list for `project` from its current
    `type`/`params` and replace its ProjectMaterial rows. Raises
    HTTPException(422) if params don't match the type's schema, or the
    type has no calculator yet."""
    try:
        material_lines = calculate_materials(project.type, project.params)
    except ValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=exc.errors(include_url=False),
        ) from exc
    except UnsupportedProjectType:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"No calculator implemented yet for project type '{project.type.value}'",
        ) from None

    template_names = [line.template_name for line in material_lines]
    templates = {
        t.name: t
        for t in db.scalars(
            select(MaterialTemplate).where(
                MaterialTemplate.project_type == project.type,
                MaterialTemplate.name.in_(template_names),
            )
        )
    }

    # Preserve the user's checked/note state across a recalculation (e.g.
    # after editing params) by carrying it over per material_template_id,
    # since deleting and recreating the rows would otherwise silently
    # discard it.
    previous_state = {
        pm.material_template_id: (pm.is_purchased, pm.user_notes) for pm in project.materials
    }

    for pm in list(project.materials):
        db.delete(pm)
    db.flush()

    for line in material_lines:
        template = templates.get(line.template_name)
        if template is None:
            # Indicates app/db/seed.py hasn't been run, or a calculator
            # references a template name that isn't seeded — a server
            # misconfiguration, not something the caller can fix.
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Material template '{line.template_name}' is not seeded",
            )
        is_purchased, user_notes = previous_state.get(template.id, (False, None))
        db.add(
            ProjectMaterial(
                project_id=project.id,
                material_template_id=template.id,
                quantity=line.quantity,
                unit=line.unit,
                calculation_notes=line.notes,
                is_purchased=is_purchased,
                user_notes=user_notes,
            )
        )


@router.get("", response_model=list[ProjectRead])
def list_projects(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[Project]:
    stmt = (
        select(Project)
        .where(Project.user_id == current_user.id)
        .order_by(Project.created_at.desc())
    )
    return list(db.scalars(stmt))


@router.post("", response_model=ProjectWithMaterials, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectWithMaterials:
    project = Project(user_id=current_user.id, **payload.model_dump())
    db.add(project)
    db.flush()

    _compute_and_persist_materials(project, db)

    db.commit()
    return _get_owned_project_with_materials(project.id, current_user, db)


def _get_owned_project_with_materials(
    project_id: uuid.UUID, current_user: User, db: Session
) -> ProjectWithMaterials:
    project = _get_owned_project(project_id, current_user, db)
    return _to_project_with_materials(project)


@router.get("/{project_id}", response_model=ProjectWithMaterials)
def get_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectWithMaterials:
    return _get_owned_project_with_materials(project_id, current_user, db)


@router.patch("/{project_id}", response_model=ProjectRead)
def update_project(
    project_id: uuid.UUID,
    payload: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Project:
    project = _get_owned_project(project_id, current_user, db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


@router.post("/{project_id}/recalculate", response_model=ProjectWithMaterials)
def recalculate_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectWithMaterials:
    project = _get_owned_project(project_id, current_user, db)
    _compute_and_persist_materials(project, db)
    db.commit()
    return _get_owned_project_with_materials(project_id, current_user, db)


def _slugify(name: str) -> str:
    normalized = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-") or "projet"


@router.get("/{project_id}/export.pdf")
def export_project_pdf(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    project = _get_owned_project(project_id, current_user, db)
    pdf_bytes = generate_shopping_list_pdf(project)
    filename = f"{_slugify(project.name)}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{project_id}/price-comparison", response_model=PriceComparisonResult)
def get_price_comparison(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PriceComparisonResult:
    project = _get_owned_project(project_id, current_user, db)
    return compare_prices_for_project(db, project)


@router.patch("/{project_id}/materials/{material_id}", response_model=ProjectMaterialRead)
def update_project_material(
    project_id: uuid.UUID,
    material_id: uuid.UUID,
    payload: ProjectMaterialUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectMaterialRead:
    project = _get_owned_project(project_id, current_user, db)
    material = next((pm for pm in project.materials if pm.id == material_id), None)
    if material is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Material not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(material, field, value)
    db.commit()
    db.refresh(material)

    return _to_material_read(material)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    project = _get_owned_project(project_id, current_user, db)
    db.delete(project)
    db.commit()

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user, get_db
from app.db.models.material_template import MaterialTemplate
from app.db.models.project import Project
from app.db.models.project_material import ProjectMaterial
from app.db.models.user import User
from app.schemas.material import ProjectMaterialRead
from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate, ProjectWithMaterials
from app.services.calculators import UnsupportedProjectType, calculate_materials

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


def _to_project_with_materials(project: Project) -> ProjectWithMaterials:
    materials = [
        ProjectMaterialRead(
            id=pm.id,
            material_template_id=pm.material_template_id,
            name=pm.material_template.name,
            category=pm.material_template.category,
            quantity=float(pm.quantity),
            unit=pm.unit,
            notes=pm.notes,
        )
        for pm in project.materials
    ]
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
        db.add(
            ProjectMaterial(
                project_id=project.id,
                material_template_id=template.id,
                quantity=line.quantity,
                unit=line.unit,
                notes=line.notes,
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


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    project = _get_owned_project(project_id, current_user, db)
    db.delete(project)
    db.commit()

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.db.models.material_template import MaterialTemplate
from app.db.models.project_type import ProjectType
from app.schemas.material import MaterialTemplateRead

router = APIRouter(prefix="/material-templates", tags=["material-templates"])


@router.get("", response_model=list[MaterialTemplateRead])
def list_material_templates(
    project_type: ProjectType | None = None, db: Session = Depends(get_db)
) -> list[MaterialTemplate]:
    stmt = select(MaterialTemplate)
    if project_type is not None:
        stmt = stmt.where(MaterialTemplate.project_type == project_type)
    return list(db.scalars(stmt.order_by(MaterialTemplate.category, MaterialTemplate.name)))

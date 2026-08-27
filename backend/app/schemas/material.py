import uuid

from pydantic import BaseModel, ConfigDict

from app.db.models.project_type import ProjectType


class ProjectMaterialRead(BaseModel):
    id: uuid.UUID
    material_template_id: uuid.UUID
    name: str
    category: str
    quantity: float
    unit: str
    calculation_notes: str | None = None
    user_notes: str | None = None
    is_purchased: bool = False


class ProjectMaterialUpdate(BaseModel):
    is_purchased: bool | None = None
    user_notes: str | None = None


class MaterialTemplateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_type: ProjectType
    name: str
    category: str
    unit: str

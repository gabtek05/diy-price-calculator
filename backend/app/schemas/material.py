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
    notes: str | None = None


class MaterialTemplateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_type: ProjectType
    name: str
    category: str
    unit: str

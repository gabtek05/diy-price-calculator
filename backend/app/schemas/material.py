import uuid

from pydantic import BaseModel, ConfigDict


class ProjectMaterialRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    material_template_id: uuid.UUID
    name: str
    category: str
    quantity: float
    unit: str
    notes: str | None = None

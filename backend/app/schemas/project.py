import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.db.models.project_type import ProjectType
from app.schemas.material import ProjectMaterialRead


class ProjectCreate(BaseModel):
    type: ProjectType
    name: str
    description: str | None = None
    location_postal_code: str | None = None
    location_country: str = "BE"
    params: dict[str, Any]


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    location_postal_code: str | None = None
    location_country: str | None = None
    params: dict[str, Any] | None = None


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    type: ProjectType
    name: str
    description: str | None = None
    location_postal_code: str | None = None
    location_country: str
    params: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class ProjectWithMaterials(ProjectRead):
    materials: list[ProjectMaterialRead] = []

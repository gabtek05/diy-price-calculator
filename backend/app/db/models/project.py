from __future__ import annotations

import enum
import uuid

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.mixins import TimestampMixin, UUIDPKMixin


class ProjectType(str, enum.Enum):
    PEINTURE = "peinture"
    CARRELAGE = "carrelage"
    PARQUET = "parquet"
    ISOLATION = "isolation"
    PLACO = "placo"


class Project(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "projects"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    type: Mapped[ProjectType] = mapped_column(
        Enum(
            ProjectType,
            name="project_type",
            values_callable=lambda enum_cls: [e.value for e in enum_cls],
        ),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    location_postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    location_country: Mapped[str] = mapped_column(String(2), default="BE", nullable=False)

    # Type-specific inputs (room dimensions, tile format, etc.), kept flexible
    # so new project types don't require a schema migration.
    params: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    user: Mapped[User] = relationship(back_populates="projects")  # noqa: F821
    materials: Mapped[list[ProjectMaterial]] = relationship(  # noqa: F821
        back_populates="project", cascade="all, delete-orphan"
    )

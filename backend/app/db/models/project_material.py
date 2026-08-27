from __future__ import annotations

import uuid

from sqlalchemy import Boolean, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.mixins import TimestampMixin, UUIDPKMixin


class ProjectMaterial(UUIDPKMixin, TimestampMixin, Base):
    """A material quantity computed for a specific project (the shopping list line)."""

    __tablename__ = "project_materials"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    material_template_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("material_templates.id"), nullable=False
    )
    quantity: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), nullable=False)
    # System-generated explanation from the calculator (e.g. surface/packaging
    # breakdown), distinct from the user's own free-text note.
    calculation_notes: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    user_notes: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    is_purchased: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    project: Mapped[Project] = relationship(back_populates="materials")  # noqa: F821
    material_template: Mapped[MaterialTemplate] = relationship(  # noqa: F821
        back_populates="project_materials"
    )

from __future__ import annotations

from sqlalchemy import Enum, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.mixins import TimestampMixin, UUIDPKMixin
from app.db.models.project_type import ProjectType


class MaterialTemplate(UUIDPKMixin, TimestampMixin, Base):
    """Catalogue of materials a given project type can require, seeded by
    app/db/seed.py. Matched to a computed MaterialLine by (project_type,
    name) in services/calculators/. `calculation_formula` documents the
    formula in a structured, human/UI-readable form (yield rates, packaging
    sizes) — the actual computation lives in services/calculators/*.py,
    not a generic interpreter of this column, to avoid a formula DSL the
    MVP doesn't need.
    """

    __tablename__ = "material_templates"

    project_type: Mapped[ProjectType] = mapped_column(
        Enum(
            ProjectType,
            name="project_type",
            values_callable=lambda enum_cls: [e.value for e in enum_cls],
        ),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), nullable=False)
    calculation_formula: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    project_materials: Mapped[list[ProjectMaterial]] = relationship(  # noqa: F821
        back_populates="material_template"
    )

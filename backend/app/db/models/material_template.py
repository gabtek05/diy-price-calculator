from __future__ import annotations

from sqlalchemy import Enum, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.mixins import TimestampMixin, UUIDPKMixin
from app.db.models.project import ProjectType


class MaterialTemplate(UUIDPKMixin, TimestampMixin, Base):
    """Catalogue of materials a given project type can require.

    `calculation_formula` describes, in structured JSON, how the calculator
    service derives the quantity of this material from a project's `params`
    (e.g. {"kind": "coverage", "source": "surface_totale_m2",
    "yield_per_unit": 10, "unit": "L"}). The calculators/ modules are the
    source of truth for interpreting it; this column keeps the mapping
    data-driven instead of hardcoded per project type.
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

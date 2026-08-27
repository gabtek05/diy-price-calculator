from pydantic import BaseModel

from app.db.models.project_type import ProjectType
from app.schemas.calculators import CarrelageParams, PeintureParams
from app.services.calculators import carrelage as carrelage_calculator
from app.services.calculators import peinture as peinture_calculator
from app.services.calculators.base import MaterialLine

_CALCULATORS: dict[ProjectType, tuple[type[BaseModel], object]] = {
    ProjectType.PEINTURE: (PeintureParams, peinture_calculator),
    ProjectType.CARRELAGE: (CarrelageParams, carrelage_calculator),
}


class UnsupportedProjectType(Exception):
    """No calculator is implemented yet for this project type."""


def calculate_materials(project_type: ProjectType, raw_params: dict) -> list[MaterialLine]:
    """Validate `raw_params` against the project type's schema and compute
    its shopping list. Raises pydantic.ValidationError on invalid params, or
    UnsupportedProjectType for project types without a calculator yet
    (parquet, isolation, placo)."""
    entry = _CALCULATORS.get(project_type)
    if entry is None:
        raise UnsupportedProjectType(project_type)
    params_cls, calculator_module = entry
    params = params_cls.model_validate(raw_params)
    return calculator_module.calculate(params)


__all__ = ["calculate_materials", "UnsupportedProjectType", "MaterialLine"]

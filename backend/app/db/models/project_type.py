import enum


class ProjectType(str, enum.Enum):
    """Lives in its own leaf module (no other db.models imports) so that
    project.py and material_template.py can both depend on it without
    creating an import cycle through app.db.base."""

    PEINTURE = "peinture"
    CARRELAGE = "carrelage"
    PARQUET = "parquet"
    ISOLATION = "isolation"
    PLACO = "placo"

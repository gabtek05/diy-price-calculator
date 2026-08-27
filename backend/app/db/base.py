from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""
    pass


# Import every model module here so Alembic's autogenerate can discover them
# via Base.metadata, without each model needing to be imported elsewhere.
from app.db.models import (  # noqa: E402,F401
    material_template,
    price,
    product,
    project,
    project_material,
    store,
    user,
)

from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.mixins import TimestampMixin, UUIDPKMixin


class Product(UUIDPKMixin, TimestampMixin, Base):
    """A product as seen on a store's website (one row per store listing,
    not a canonical/deduplicated product — matching products across stores
    is a Phase 5 concern)."""

    __tablename__ = "products"

    store_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    brand: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ean: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    url: Mapped[str] = mapped_column(String(1000), nullable=False)

    store: Mapped[Store] = relationship(back_populates="products")  # noqa: F821
    prices: Mapped[list[Price]] = relationship(  # noqa: F821
        back_populates="product", cascade="all, delete-orphan"
    )

"""Base declarativa e mixins compartilhados para os modelos ORM."""

from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# Schema configurável — usado em __table_args__ dos modelos.
# SQL Server: "order_api"  |  Oracle: "ORDER_API"
DB_SCHEMA = "order_api"


class Base(DeclarativeBase):
    """DeclarativeBase compartilhada por todos os modelos."""

    pass


class TimestampMixin:
    """Mixin que adiciona created_at e updated_at a qualquer modelo."""

    created_at: Mapped[datetime] = mapped_column(default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(
        default=None, onupdate=func.now()
    )

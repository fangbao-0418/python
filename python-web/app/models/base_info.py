"""base_info model."""
from __future__ import annotations

from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class BaseInfo(Base):
    """ BaseInfo """
    __tablename__ = "base_info"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    age: Mapped[int] = mapped_column(Integer(), nullable=False, index=True)
    birthday_time: Mapped[int] = mapped_column(Integer(), nullable=False, index=True)
    interest: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

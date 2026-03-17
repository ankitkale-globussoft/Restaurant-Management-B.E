from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Float, Integer
from typing import List

from app.models.base import Base
from app.models.associations import menu_item_addon

class Addon(Base):
    __tablename__ = "addon"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)

    menu_items: Mapped[List["MenuItem"]] = relationship("MenuItem", secondary=menu_item_addon, back_populates="addons")

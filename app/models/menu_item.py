from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Float, Integer, ForeignKey, Boolean
from typing import List, Optional, TYPE_CHECKING

from app.models.base import Base
from app.models.associations import menu_item_addon

if TYPE_CHECKING:
    from app.models.recipe import RecipeItem

class MenuItem(Base):
    __tablename__ = "menu_item"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    category_id: Mapped[int] = mapped_column(Integer, ForeignKey("category.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(500))
    base_price: Mapped[float] = mapped_column(Float, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    category: Mapped["Category"] = relationship("Category", back_populates="items")
    variants: Mapped[List["MenuItemVariant"]] = relationship("MenuItemVariant", back_populates="menu_item", cascade="all, delete-orphan")
    addons: Mapped[List["Addon"]] = relationship("Addon", secondary=menu_item_addon, back_populates="menu_items")
    recipe_ingredients: Mapped[List["RecipeItem"]] = relationship("RecipeItem", back_populates="menu_item", cascade="all, delete-orphan")

class MenuItemVariant(Base):
    __tablename__ = "menu_item_variant"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    menu_item_id: Mapped[int] = mapped_column(Integer, ForeignKey("menu_item.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price_modifier: Mapped[float] = mapped_column(Float, default=0.0)

    menu_item: Mapped["MenuItem"] = relationship("MenuItem", back_populates="variants")

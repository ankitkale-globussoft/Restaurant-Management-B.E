from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Float, Integer, ForeignKey, DateTime
from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.recipe import RecipeItem

class Ingredient(Base):
    __tablename__ = "ingredient"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    unit: Mapped[str] = mapped_column(String, nullable=False) # e.g., "kg", "pcs", "ml"
    minimum_stock: Mapped[float] = mapped_column(Float, default=0.0)

    # Relationships
    stock: Mapped["Stock"] = relationship("Stock", back_populates="ingredient", uselist=False, cascade="all, delete-orphan")
    transactions: Mapped[List["StockTransaction"]] = relationship("StockTransaction", back_populates="ingredient", cascade="all, delete-orphan")
    menu_item_recipes: Mapped[List["RecipeItem"]] = relationship("RecipeItem", back_populates="ingredient", cascade="all, delete-orphan")

class Stock(Base):
    __tablename__ = "stock"

    ingredient_id: Mapped[int] = mapped_column(Integer, ForeignKey("ingredient.id"), primary_key=True)
    quantity: Mapped[float] = mapped_column(Float, default=0.0)

    # Relationships
    ingredient: Mapped["Ingredient"] = relationship("Ingredient", back_populates="stock")

class StockTransaction(Base):
    __tablename__ = "stock_transaction"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    ingredient_id: Mapped[int] = mapped_column(Integer, ForeignKey("ingredient.id"), nullable=False)
    change: Mapped[float] = mapped_column(Float, nullable=False) # Positive for addition, negative for deduction
    reason: Mapped[str] = mapped_column(String, nullable=False) # e.g., "SALE", "REFILL", "WASTAGE"
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    ingredient: Mapped["Ingredient"] = relationship("Ingredient", back_populates="transactions")

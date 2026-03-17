import enum
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Float, Enum as SqlEnum, ForeignKey, DateTime
from typing import List, Optional

from app.models.base import Base

class OrderStatus(str, enum.Enum):
    PENDING = "PENDING"
    PREPARING = "PREPARING"
    READY = "READY"
    SERVED = "SERVED"
    PAID = "PAID"
    CANCELLED = "CANCELLED"

class Order(Base):
    __tablename__ = "order"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    table_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("table.id"), nullable=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"), nullable=False)
    order_status: Mapped[OrderStatus] = mapped_column(
        SqlEnum(OrderStatus), 
        default=OrderStatus.PENDING,
        nullable=False
    )
    subtotal: Mapped[float] = mapped_column(Float, default=0.0)
    tax: Mapped[float] = mapped_column(Float, default=0.0)
    total: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    table = relationship("Table")
    user = relationship("User")
    items: Mapped[List["OrderItem"]] = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")

class OrderItem(Base):
    __tablename__ = "order_item"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(Integer, ForeignKey("order.id"), nullable=False)
    menu_item_id: Mapped[int] = mapped_column(Integer, ForeignKey("menu_item.id"), nullable=False)
    variant_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("menu_item_variant.id"), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    price: Mapped[float] = mapped_column(Float, nullable=False) # Unit price at time of order

    # Relationships
    order = relationship("Order", back_populates="items")
    menu_item = relationship("MenuItem")
    variant = relationship("MenuItemVariant")
    addons: Mapped[List["OrderItemAddon"]] = relationship("OrderItemAddon", back_populates="order_item", cascade="all, delete-orphan")

class OrderItemAddon(Base):
    __tablename__ = "order_item_addon"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_item_id: Mapped[int] = mapped_column(Integer, ForeignKey("order_item.id"), nullable=False)
    addon_id: Mapped[int] = mapped_column(Integer, ForeignKey("addon.id"), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False) # Price at time of order

    # Relationships
    order_item = relationship("OrderItem", back_populates="addons")
    addon = relationship("Addon")

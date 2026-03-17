from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime
from app.models.order import OrderStatus

# --- OrderItemAddon ---
class OrderItemAddonBase(BaseModel):
    addon_id: int
    price: float

class OrderItemAddonCreate(OrderItemAddonBase):
    pass

class OrderItemAddonRead(OrderItemAddonBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# --- OrderItem ---
class OrderItemBase(BaseModel):
    menu_item_id: int
    variant_id: Optional[int] = None
    quantity: int = 1
    price: float

class OrderItemCreate(OrderItemBase):
    addons: List[OrderItemAddonCreate] = []

class OrderItemRead(OrderItemBase):
    id: int
    addons: List[OrderItemAddonRead] = []
    model_config = ConfigDict(from_attributes=True)

# --- Order ---
class OrderBase(BaseModel):
    table_id: Optional[int] = None
    order_status: OrderStatus = OrderStatus.PENDING

class OrderCreate(OrderBase):
    items: List[OrderItemCreate]

class OrderUpdate(BaseModel):
    table_id: Optional[int] = None
    order_status: Optional[OrderStatus] = None
    # Support adding/removing items via a more complex update logic if needed
    # For now, simple status updates.

class OrderRead(OrderBase):
    id: int
    user_id: int
    subtotal: float
    tax: float
    total: float
    created_at: datetime
    items: List[OrderItemRead]
    model_config = ConfigDict(from_attributes=True)

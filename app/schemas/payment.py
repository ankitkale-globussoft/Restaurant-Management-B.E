from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime
from app.models.payment import PaymentMethod

# --- Payment ---
class PaymentBase(BaseModel):
    invoice_id: int
    payment_method: PaymentMethod
    amount: float

class PaymentCreate(PaymentBase):
    pass

class PaymentRead(PaymentBase):
    id: int
    paid_at: datetime
    model_config = ConfigDict(from_attributes=True)

# --- Invoice ---
class InvoiceBase(BaseModel):
    order_id: int
    subtotal: float
    tax: float
    discount: float = 0.0
    total: float

class InvoiceRead(InvoiceBase):
    id: int
    created_at: datetime
    payments: List[PaymentRead] = []
    model_config = ConfigDict(from_attributes=True)

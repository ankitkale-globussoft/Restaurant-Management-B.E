from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Any

from app.api.dependencies.database import AsyncSessionDep
from app.api.dependencies.auth import get_current_active_user
from app.schemas.payment import InvoiceRead, PaymentRead, PaymentCreate
from app.services.payment import payment_service

router = APIRouter()

@router.get("/invoices/{id}", response_model=InvoiceRead)
async def get_invoice(
    db: AsyncSessionDep,
    id: int,
    current_user: Any = Depends(get_current_active_user),
):
    """Get detailed invoice information with payments."""
    invoice = await payment_service.get_invoice(db, id=id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice

@router.post("/invoices/generate/{order_id}", response_model=InvoiceRead)
async def generate_invoice(
    db: AsyncSessionDep,
    order_id: int,
    current_user: Any = Depends(get_current_active_user),
):
    """Generate an invoice for a finalized order."""
    return await payment_service.generate_invoice(db, order_id=order_id)

@router.post("/payments/", response_model=PaymentRead, status_code=status.HTTP_201_CREATED)
async def process_payment(
    db: AsyncSessionDep,
    obj_in: PaymentCreate,
    current_user: Any = Depends(get_current_active_user),
):
    """
    Process a payment for an invoice. 
    Supports single or split payments.
    Automatically marks order as PAID when balance reaches zero.
    """
    return await payment_service.process_payment(db, obj_in=obj_in)

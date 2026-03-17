from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime
from fastapi import HTTPException

from app.repositories.payment import invoice_repo, payment_repo
from app.services.order import order_service
from app.models.payment import Invoice, Payment, PaymentMethod
from app.models.order import OrderStatus
from app.schemas.payment import PaymentCreate

class PaymentService:
    async def get_invoice(self, db: AsyncSession, id: int) -> Optional[Invoice]:
        return await invoice_repo.get_with_payments(db, id=id)

    async def generate_invoice(self, db: AsyncSession, order_id: int) -> Invoice:
        # Check if invoice already exists
        existing = await invoice_repo.get_by_order_id(db, order_id=order_id)
        if existing:
            return existing

        # Fetch order details
        order = await order_service.get_order(db, id=order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        # Create invoice
        invoice = Invoice(
            order_id=order_id,
            subtotal=order.subtotal,
            tax=order.tax,
            discount=0.0,
            total=order.total
        )
        db.add(invoice)
        await db.commit()
        await db.refresh(invoice)
        return await invoice_repo.get_with_payments(db, id=invoice.id)

    async def process_payment(self, db: AsyncSession, obj_in: PaymentCreate) -> Payment:
        # 1. Fetch Invoice
        invoice = await invoice_repo.get_with_payments(db, id=obj_in.invoice_id)
        if not invoice:
            raise HTTPException(status_code=404, detail="Invoice not found")

        # 2. Calculate current paid amount
        current_paid = sum(p.amount for p in invoice.payments)
        remaining = invoice.total - current_paid

        if obj_in.amount > remaining + 0.01: # Small epsilon for float
            raise HTTPException(status_code=400, detail=f"Payment amount exceeds remaining balance ({remaining})")

        # 3. Create Payment
        payment = await payment_repo.create(db, obj_in=obj_in)

        # 4. Check if fully paid
        if abs(current_paid + obj_in.amount - invoice.total) < 0.01:
            # Mark order as PAID
            await order_service.update_status(db, id=invoice.order_id, status=OrderStatus.PAID)

        return payment

payment_service = PaymentService()

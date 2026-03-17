from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional

from app.models.payment import Invoice, Payment
from app.repositories.base import BaseRepository
from app.schemas.payment import PaymentCreate

class InvoiceRepository(BaseRepository[Invoice, None, None]):
    async def get_with_payments(self, db: AsyncSession, id: int) -> Optional[Invoice]:
        result = await db.execute(
            select(Invoice)
            .options(selectinload(Invoice.payments))
            .filter(Invoice.id == id)
        )
        return result.scalars().first()

    async def get_by_order_id(self, db: AsyncSession, order_id: int) -> Optional[Invoice]:
        result = await db.execute(
            select(Invoice)
            .options(selectinload(Invoice.payments))
            .filter(Invoice.order_id == order_id)
        )
        return result.scalars().first()

class PaymentRepository(BaseRepository[Payment, PaymentCreate, None]):
    async def get_by_invoice(self, db: AsyncSession, invoice_id: int) -> List[Payment]:
        result = await db.execute(
            select(Payment).filter(Payment.invoice_id == invoice_id)
        )
        return list(result.scalars().all())

invoice_repo = InvoiceRepository(Invoice)
payment_repo = PaymentRepository(Payment)

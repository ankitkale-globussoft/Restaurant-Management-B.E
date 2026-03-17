from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional

from app.models.order import Order, OrderItem, OrderItemAddon
from app.repositories.base import BaseRepository
from app.schemas.order import OrderUpdate

class OrderRepository(BaseRepository[Order, OrderUpdate, OrderUpdate]):
    async def get_with_details(self, db: AsyncSession, id: int) -> Optional[Order]:
        result = await db.execute(
            select(Order)
            .options(
                selectinload(Order.items).selectinload(OrderItem.addons),
                selectinload(Order.items).selectinload(OrderItem.menu_item),
                selectinload(Order.items).selectinload(OrderItem.variant)
            )
            .filter(Order.id == id)
        )
        return result.scalars().first()

    async def get_active_orders(self, db: AsyncSession) -> List[Order]:
        result = await db.execute(
            select(Order)
            .options(selectinload(Order.items))
            .filter(Order.order_status.in_(["PENDING", "PREPARING", "READY", "SERVED"]))
        )
        return list(result.scalars().all())

order_repo = OrderRepository(Order)

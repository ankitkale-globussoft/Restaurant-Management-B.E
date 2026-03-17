from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime

from app.repositories.order import order_repo
from app.repositories.table import table_repo
from app.services.restaurant import restaurant_service
from app.models.order import Order, OrderItem, OrderItemAddon, OrderStatus
from app.models.table import TableStatus
from app.schemas.order import OrderCreate, OrderUpdate
from app.services.inventory import inventory_service
from app.services.sync import sync_service
from app.repositories.menu import menu_item_repo

class OrderService:
    async def create_order(self, db: AsyncSession, obj_in: OrderCreate, user_id: int) -> Order:
        # 1. Fetch restaurant settings for tax calculation
        settings = await restaurant_service.get_settings(db)
        tax_perc = settings.tax_percentage or 0.0

        # 2. Create Order object
        db_obj = Order(
            table_id=obj_in.table_id,
            user_id=user_id,
            order_status=obj_in.order_status,
            subtotal=0.0,
            tax=0.0,
            total=0.0
        )
        
        # 3. Add Items and Addons, calculating subtotal
        current_subtotal = 0.0
        for item_in in obj_in.items:
            # Calculate item price (variant or base) + addons if any
            # In production, we should verify these prices from the database
            # For simplicity, we use the price sent by client or implement lookups
            item_price = item_in.price
            order_item = OrderItem(
                menu_item_id=item_in.menu_item_id,
                variant_id=item_in.variant_id,
                quantity=item_in.quantity,
                price=item_price
            )
            
            item_total_price = item_price * item_in.quantity
            
            for addon_in in item_in.addons:
                order_item.addons.append(OrderItemAddon(
                    addon_id=addon_in.addon_id,
                    price=addon_in.price
                ))
                item_total_price += (addon_in.price * item_in.quantity)
            
            current_subtotal += item_total_price
            db_obj.items.append(order_item)

        # 4. Final Totals
        db_obj.subtotal = current_subtotal
        db_obj.tax = (current_subtotal * tax_perc) / 100
        db_obj.total = db_obj.subtotal + db_obj.tax

        db.add(db_obj)
        
        # 5. Update Table Status if applicable
        if obj_in.table_id:
            table = await table_repo.get(db, id=obj_in.table_id)
            if table:
                table.status = TableStatus.OCCUPIED
                db.add(table)

        await db.commit()
        await db.refresh(db_obj)

        # Log Sync Event
        await sync_service.log_event(
            db,
            entity_type="ORDER",
            entity_id=db_obj.id,
            operation="CREATE",
            payload={"table_id": db_obj.table_id, "total": db_obj.total}
        )

        return await order_repo.get_with_details(db, id=db_obj.id)

    async def get_orders(self, db: AsyncSession) -> List[Order]:
        return await order_repo.get_multi(db)

    async def get_order(self, db: AsyncSession, id: int) -> Optional[Order]:
        return await order_repo.get_with_details(db, id=id)

    async def update_status(self, db: AsyncSession, id: int, status: OrderStatus) -> Optional[Order]:
        db_obj = await order_repo.get(db, id=id)
        if not db_obj:
            return None
        
        db_obj.order_status = status
        
        # If order is PAID, deduct stock
        if status == OrderStatus.PAID:
            await self._deduct_stock_for_order(db, order=db_obj)

        # If order is PAID or CANCELLED, free up the table
        if status in [OrderStatus.PAID, OrderStatus.CANCELLED] and db_obj.table_id:
            table = await table_repo.get(db, id=db_obj.table_id)
            if table:
                table.status = TableStatus.AVAILABLE
                db.add(table)
                
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return await order_repo.get_with_details(db, id=id)

    async def _deduct_stock_for_order(self, db: AsyncSession, order: Order):
        for item in order.items:
            # Fetch menu item with ingredients
            menu_item = await menu_item_repo.get_with_details(db, id=item.menu_item_id)
            if menu_item and menu_item.recipe_ingredients:
                for recipe_item in menu_item.recipe_ingredients:
                    # Deduct stock based on recipe quantity
                    await inventory_service.update_stock(
                        db,
                        ingredient_id=recipe_item.ingredient_id,
                        quantity_change=-(item.quantity * recipe_item.quantity_required),
                        reason=f"SALE (Order #{order.id})"
                    )

order_service = OrderService()

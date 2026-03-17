from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime
from fastapi import HTTPException

from app.repositories.inventory import ingredient_repo, stock_repo, stock_transaction_repo
from app.services.sync import sync_service
from app.models.inventory import Ingredient, Stock, StockTransaction
from app.schemas.inventory import IngredientCreate, StockUpdate

class InventoryService:
    async def create_ingredient(self, db: AsyncSession, obj_in: IngredientCreate) -> Ingredient:
        ingredient = await ingredient_repo.create(db, obj_in=obj_in)
        # Initialize stock
        stock = Stock(ingredient_id=ingredient.id, quantity=0.0)
        db.add(stock)
        await db.commit()
        await db.refresh(ingredient)
        return ingredient

    async def update_stock(self, db: AsyncSession, ingredient_id: int, quantity_change: float, reason: str) -> Stock:
        stock = await stock_repo.get_by_ingredient(db, ingredient_id=ingredient_id)
        if not stock:
            raise HTTPException(status_code=404, detail="Ingredient stock not found")
        
        stock.quantity += quantity_change
        
        # Log transaction
        transaction = StockTransaction(
            ingredient_id=ingredient_id,
            change=quantity_change,
            reason=reason
        )
        db.add(transaction)
        db.add(stock)
        await db.commit()
        await db.refresh(stock)

        # Log Sync Event
        await sync_service.log_event(
            db,
            entity_type="STOCK",
            entity_id=ingredient_id,
            operation="UPDATE",
            payload={"quantity_change": quantity_change, "new_quantity": stock.quantity, "reason": reason}
        )

        return stock

    async def get_low_stock(self, db: AsyncSession) -> List[Ingredient]:
        ingredients = await ingredient_repo.get_with_stock(db)
        return [i for i in ingredients if i.stock and i.stock.quantity < i.minimum_stock]

inventory_service = InventoryService()

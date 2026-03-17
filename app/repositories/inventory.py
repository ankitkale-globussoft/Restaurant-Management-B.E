from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional

from app.models.inventory import Ingredient, Stock, StockTransaction
from app.repositories.base import BaseRepository
from app.schemas.inventory import IngredientCreate, StockUpdate

class IngredientRepository(BaseRepository[Ingredient, IngredientCreate, IngredientCreate]):
    async def get_with_stock(self, db: AsyncSession) -> List[Ingredient]:
        result = await db.execute(
            select(Ingredient).options(selectinload(Ingredient.stock))
        )
        return list(result.scalars().all())

class StockRepository(BaseRepository[Stock, None, StockUpdate]):
    async def get_by_ingredient(self, db: AsyncSession, ingredient_id: int) -> Optional[Stock]:
        result = await db.execute(
            select(Stock).filter(Stock.ingredient_id == ingredient_id)
        )
        return result.scalars().first()

class StockTransactionRepository(BaseRepository[StockTransaction, None, None]):
    async def get_by_ingredient(self, db: AsyncSession, ingredient_id: int) -> List[StockTransaction]:
        result = await db.execute(
            select(StockTransaction).filter(StockTransaction.ingredient_id == ingredient_id).order_by(StockTransaction.created_at.desc())
        )
        return list(result.scalars().all())

ingredient_repo = IngredientRepository(Ingredient)
stock_repo = StockRepository(Stock)
stock_transaction_repo = StockTransactionRepository(StockTransaction)

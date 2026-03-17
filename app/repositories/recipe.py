from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional

from app.models.recipe import RecipeItem
from app.models.inventory import Ingredient
from app.repositories.base import BaseRepository

class RecipeRepository(BaseRepository[RecipeItem, None, None]):
    async def get_by_menu_item(self, db: AsyncSession, menu_item_id: int) -> List[RecipeItem]:
        result = await db.execute(
            select(RecipeItem)
            .options(selectinload(RecipeItem.ingredient))
            .filter(RecipeItem.menu_item_id == menu_item_id)
        )
        return list(result.scalars().all())

    async def get_by_item_and_ingredient(self, db: AsyncSession, menu_item_id: int, ingredient_id: int) -> Optional[RecipeItem]:
        result = await db.execute(
            select(RecipeItem)
            .filter(RecipeItem.menu_item_id == menu_item_id, RecipeItem.ingredient_id == ingredient_id)
        )
        return result.scalars().first()

recipe_repo = RecipeRepository(RecipeItem)

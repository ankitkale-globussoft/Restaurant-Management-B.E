from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional

from app.models.category import Category
from app.models.menu_item import MenuItem, MenuItemVariant
from app.models.addon import Addon
from app.repositories.base import BaseRepository
from app.schemas.menu import CategoryUpdate, MenuItemUpdate, AddonUpdate

class CategoryRepository(BaseRepository[Category, CategoryUpdate, CategoryUpdate]):
    async def get_all_with_items(self, db: AsyncSession) -> List[Category]:
        # Optimization: use selectinload to avoid N+1 queries for items, variants, and addons
        result = await db.execute(
            select(Category)
            .options(
                selectinload(Category.items).selectinload(MenuItem.variants),
                selectinload(Category.items).selectinload(MenuItem.addons)
            )
            .order_by(Category.display_order)
        )
        return list(result.scalars().all())

class MenuItemRepository(BaseRepository[MenuItem, MenuItemUpdate, MenuItemUpdate]):
    async def get_with_details(self, db: AsyncSession, id: int) -> Optional[MenuItem]:
        result = await db.execute(
            select(MenuItem)
            .options(
                selectinload(MenuItem.variants),
                selectinload(MenuItem.addons),
                selectinload(MenuItem.recipe_ingredients).selectinload(RecipeItem.ingredient)
            )
            .filter(MenuItem.id == id)
        )
        return result.scalars().first()

class AddonRepository(BaseRepository[Addon, AddonUpdate, AddonUpdate]):
    pass

category_repo = CategoryRepository(Category)
menu_item_repo = MenuItemRepository(MenuItem)
addon_repo = AddonRepository(Addon)

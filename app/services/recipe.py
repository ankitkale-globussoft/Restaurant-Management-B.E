from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from fastapi import HTTPException

from app.repositories.recipe import recipe_repo
from app.repositories.menu import menu_item_repo
from app.models.recipe import RecipeItem
from app.schemas.recipe import RecipeItemLink, RecipeItemUpdate

class RecipeService:
    async def link_ingredient(self, db: AsyncSession, menu_item_id: int, obj_in: RecipeItemLink) -> RecipeItem:
        # Check if menu item exists
        menu_item = await menu_item_repo.get(db, id=menu_item_id)
        if not menu_item:
            raise HTTPException(status_code=404, detail="Menu item not found")

        # Check if already linked
        existing = await recipe_repo.get_by_item_and_ingredient(db, menu_item_id, obj_in.ingredient_id)
        if existing:
            existing.quantity_required = obj_in.quantity_required
            db.add(existing)
            await db.commit()
            await db.refresh(existing)
            return existing
        
        # Create new link
        db_obj = RecipeItem(
            menu_item_id=menu_item_id,
            ingredient_id=obj_in.ingredient_id,
            quantity_required=obj_in.quantity_required
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def remove_ingredient(self, db: AsyncSession, menu_item_id: int, ingredient_id: int):
        existing = await recipe_repo.get_by_item_and_ingredient(db, menu_item_id, ingredient_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Recipe item not found")
        
        await recipe_repo.remove(db, id=existing.id)

    async def get_recipe(self, db: AsyncSession, menu_item_id: int) -> List[RecipeItem]:
        return await recipe_repo.get_by_menu_item(db, menu_item_id=menu_item_id)

recipe_service = RecipeService()

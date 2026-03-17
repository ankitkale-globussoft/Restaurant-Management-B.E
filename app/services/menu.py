from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.repositories.menu import category_repo, menu_item_repo, addon_repo
from app.models.category import Category
from app.models.menu_item import MenuItem, MenuItemVariant
from app.models.addon import Addon
from app.schemas.menu import (
    CategoryCreate, CategoryUpdate, 
    MenuItemCreate, MenuItemUpdate,
    AddonCreate, AddonUpdate,
    MenuItemVariantCreate
)
from app.services.sync import sync_service

class MenuService:
    # --- Category Operations ---
    async def create_category(self, db: AsyncSession, obj_in: CategoryCreate) -> Category:
        db_obj = await category_repo.create(db, obj_in=obj_in)
        await sync_service.log_event(
            db, entity_type="CATEGORY", entity_id=db_obj.id, operation="CREATE", payload=obj_in.model_dump()
        )
        return db_obj

    async def get_categories(self, db: AsyncSession) -> List[Category]:
        return await category_repo.get_all_with_items(db)

    # --- MenuItem Operations ---
    async def create_menu_item(self, db: AsyncSession, obj_in: MenuItemCreate) -> MenuItem:
        item_data = obj_in.model_dump(exclude={"addon_ids"})
        db_obj = MenuItem(**item_data)
        
        if obj_in.addon_ids:
            # Load addons and associate
            for addon_id in obj_in.addon_ids:
                addon = await addon_repo.get(db, id=addon_id)
                if addon:
                    db_obj.addons.append(addon)
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        # Log Sync Event
        await sync_service.log_event(
            db, entity_type="MENU_ITEM", entity_id=db_obj.id, operation="CREATE", payload=obj_in.model_dump()
        )

        return await menu_item_repo.get_with_details(db, id=db_obj.id)

    async def update_menu_item(self, db: AsyncSession, id: int, obj_in: MenuItemUpdate) -> Optional[MenuItem]:
        db_obj = await menu_item_repo.get_with_details(db, id=id)
        if not db_obj:
            return None
            
        update_data = obj_in.model_dump(exclude_unset=True, exclude={"addon_ids"})
        for field, value in update_data.items():
            setattr(db_obj, field, value)
            
        if obj_in.addon_ids is not None:
            db_obj.addons = [] # Clear existing
            for addon_id in obj_in.addon_ids:
                addon = await addon_repo.get(db, id=addon_id)
                if addon:
                    db_obj.addons.append(addon)
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def deactivate_item(self, db: AsyncSession, id: int) -> Optional[MenuItem]:
        return await menu_item_repo.update(db, db_obj=await menu_item_repo.get(db, id=id), obj_in={"is_active": False})

    # --- Variant Operations ---
    async def add_variant(self, db: AsyncSession, menu_item_id: int, obj_in: MenuItemVariantCreate) -> MenuItemVariant:
        db_obj = MenuItemVariant(**obj_in.model_dump(), menu_item_id=menu_item_id)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    # --- Addon Operations ---
    async def create_addon(self, db: AsyncSession, obj_in: AddonCreate) -> Addon:
        return await addon_repo.create(db, obj_in=obj_in)

    async def list_addons(self, db: AsyncSession) -> List[Addon]:
        return await addon_repo.get_multi(db)

menu_service = MenuService()

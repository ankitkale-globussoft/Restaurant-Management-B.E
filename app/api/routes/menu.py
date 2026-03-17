from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Any

from app.api.dependencies.database import AsyncSessionDep
from app.api.dependencies.auth import get_current_active_user, RequirePermissions
from app.schemas.menu import (
    CategoryRead, CategoryCreate, CategoryUpdate, CategoryWithItems,
    MenuItemRead, MenuItemCreate, MenuItemUpdate,
    AddonRead, AddonCreate,
    MenuItemVariantRead, MenuItemVariantCreate
)
from app.services.menu import menu_service

router = APIRouter()

# --- Categories ---

@router.post("/categories", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    db: AsyncSessionDep,
    obj_in: CategoryCreate,
    current_user: Any = Depends(RequirePermissions(["manage_staff"])),
):
    return await menu_service.create_category(db, obj_in=obj_in)

@router.get("/categories", response_model=List[CategoryWithItems])
async def list_categories(
    db: AsyncSessionDep,
    current_user: Any = Depends(get_current_active_user),
):
    return await menu_service.get_categories(db)

# --- Menu Items ---

@router.post("/items", response_model=MenuItemRead, status_code=status.HTTP_201_CREATED)
async def create_menu_item(
    db: AsyncSessionDep,
    obj_in: MenuItemCreate,
    current_user: Any = Depends(RequirePermissions(["manage_staff"])),
):
    return await menu_service.create_menu_item(db, obj_in=obj_in)

@router.put("/items/{item_id}", response_model=MenuItemRead)
async def update_menu_item(
    db: AsyncSessionDep,
    item_id: int,
    obj_in: MenuItemUpdate,
    current_user: Any = Depends(RequirePermissions(["manage_staff"])),
):
    item = await menu_service.update_menu_item(db, id=item_id, obj_in=obj_in)
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return item

@router.patch("/items/{item_id}/deactivate", response_model=MenuItemRead)
async def deactivate_menu_item(
    db: AsyncSessionDep,
    item_id: int,
    current_user: Any = Depends(RequirePermissions(["manage_staff"])),
):
    item = await menu_service.deactivate_item(db, id=item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return item

# --- Variants ---

@router.post("/items/{item_id}/variants", response_model=MenuItemVariantRead, status_code=status.HTTP_201_CREATED)
async def add_item_variant(
    db: AsyncSessionDep,
    item_id: int,
    obj_in: MenuItemVariantCreate,
    current_user: Any = Depends(RequirePermissions(["manage_staff"])),
):
    return await menu_service.add_variant(db, menu_item_id=item_id, obj_in=obj_in)

# --- Addons ---

@router.post("/addons", response_model=AddonRead, status_code=status.HTTP_201_CREATED)
async def create_addon(
    db: AsyncSessionDep,
    obj_in: AddonCreate,
    current_user: Any = Depends(RequirePermissions(["manage_staff"])),
):
    return await menu_service.create_addon(db, obj_in=obj_in)

@router.get("/addons", response_model=List[AddonRead])
async def list_addons(
    db: AsyncSessionDep,
    current_user: Any = Depends(get_current_active_user),
):
    return await menu_service.list_addons(db)

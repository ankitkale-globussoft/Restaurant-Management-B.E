from fastapi import APIRouter, Depends
from typing import Any

from app.api.dependencies.database import AsyncSessionDep
from app.api.dependencies.auth import get_current_active_user, RequirePermissions
from app.schemas.restaurant import RestaurantSettingsRead, RestaurantSettingsUpdate
from app.services.restaurant import restaurant_service

router = APIRouter()

@router.get("/settings", response_model=RestaurantSettingsRead)
async def get_restaurant_settings(
    db: AsyncSessionDep,
    current_user: Any = Depends(get_current_active_user),
) -> Any:
    """
    Get restaurant configuration settings.
    Accessible by any authenticated user.
    """
    return await restaurant_service.get_settings(db)

@router.put("/settings", response_model=RestaurantSettingsRead)
async def update_restaurant_settings(
    db: AsyncSessionDep,
    obj_in: RestaurantSettingsUpdate,
    current_user: Any = Depends(RequirePermissions(["manage_staff"])),
) -> Any:
    """
    Update restaurant configuration settings.
    Restricted to users with 'manage_staff' (Admin) permission.
    """
    return await restaurant_service.update_settings(db, obj_in=obj_in)

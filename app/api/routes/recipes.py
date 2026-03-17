from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Any

from app.api.dependencies.database import AsyncSessionDep
from app.api.dependencies.auth import RequirePermissions
from app.schemas.recipe import RecipeItemRead, RecipeItemLink, MenuItemRecipeRead
from app.services.recipe import recipe_service
from app.repositories.menu import menu_item_repo

router = APIRouter()

@router.post("/{menu_item_id}/recipe", response_model=RecipeItemRead, status_code=status.HTTP_201_CREATED)
async def link_recipe_ingredient(
    db: AsyncSessionDep,
    menu_item_id: int,
    obj_in: RecipeItemLink,
    current_user: Any = Depends(RequirePermissions(["manage_inventory"])),
):
    """Add or update an ingredient in a menu item's recipe."""
    return await recipe_service.link_ingredient(db, menu_item_id=menu_item_id, obj_in=obj_in)

@router.get("/{menu_item_id}/recipe", response_model=List[RecipeItemRead])
async def get_menu_item_recipe(
    db: AsyncSessionDep,
    menu_item_id: int,
):
    """Get the full recipe for a menu item."""
    items = await recipe_service.get_recipe(db, menu_item_id=menu_item_id)
    # Map to schema with extra info
    results = []
    for item in items:
        results.append(RecipeItemRead(
            id=item.id,
            menu_item_id=item.menu_item_id,
            ingredient_id=item.ingredient_id,
            quantity_required=item.quantity_required,
            ingredient_name=item.ingredient.name if item.ingredient else None,
            unit=item.ingredient.unit if item.ingredient else None
        ))
    return results

@router.delete("/{menu_item_id}/recipe/{ingredient_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_recipe_ingredient(
    db: AsyncSessionDep,
    menu_item_id: int,
    ingredient_id: int,
    current_user: Any = Depends(RequirePermissions(["manage_inventory"])),
):
    """Remove an ingredient from a menu item's recipe."""
    await recipe_service.remove_ingredient(db, menu_item_id=menu_item_id, ingredient_id=ingredient_id)
    return None

from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Any

from app.api.dependencies.database import AsyncSessionDep
from app.api.dependencies.auth import get_current_active_user, RequirePermissions
from app.schemas.inventory import IngredientRead, IngredientCreate, IngredientWithStock, StockTransactionRead
from app.services.inventory import inventory_service
from app.repositories.inventory import ingredient_repo, stock_transaction_repo

router = APIRouter()

@router.post("/ingredients/", response_model=IngredientRead, status_code=status.HTTP_201_CREATED)
async def create_ingredient(
    db: AsyncSessionDep,
    obj_in: IngredientCreate,
    current_user: Any = Depends(RequirePermissions(["manage_inventory"])),
):
    """Create a new ingredient and initialize its stock."""
    return await inventory_service.create_ingredient(db, obj_in=obj_in)

@router.get("/ingredients/", response_model=List[IngredientRead])
async def list_ingredients(
    db: AsyncSessionDep,
    current_user: Any = Depends(get_current_active_user),
):
    """List all ingredients."""
    return await ingredient_repo.get_multi(db)

@router.get("/alerts/", response_model=List[IngredientRead])
async def get_low_stock_alerts(
    db: AsyncSessionDep,
    current_user: Any = Depends(get_current_active_user),
):
    """Fetch ingredients where stock is below minimum level."""
    return await inventory_service.get_low_stock(db)

@router.post("/stock/transaction", status_code=status.HTTP_201_CREATED)
async def manual_stock_adjustment(
    db: AsyncSessionDep,
    ingredient_id: int,
    change: float,
    reason: str,
    current_user: Any = Depends(RequirePermissions(["manage_inventory"])),
):
    """Manually adjust stock (refill, wastage, etc.)."""
    return await inventory_service.update_stock(db, ingredient_id=ingredient_id, quantity_change=change, reason=reason)

@router.get("/transactions/{ingredient_id}", response_model=List[StockTransactionRead])
async def get_ingredient_transactions(
    db: AsyncSessionDep,
    ingredient_id: int,
    current_user: Any = Depends(get_current_active_user),
):
    """Get history of stock changes for an ingredient."""
    return await stock_transaction_repo.get_by_ingredient(db, ingredient_id=ingredient_id)

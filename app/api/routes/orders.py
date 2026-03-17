from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Any, Optional

from app.api.dependencies.database import AsyncSessionDep
from app.api.dependencies.auth import get_current_active_user, RequirePermissions
from app.schemas.order import OrderRead, OrderCreate, OrderUpdate
from app.services.order import order_service
from app.models.order import OrderStatus

router = APIRouter()

@router.post("/", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create_order(
    db: AsyncSessionDep,
    obj_in: OrderCreate,
    current_user: Any = Depends(get_current_active_user),
):
    """
    Create a new order. 
    Automatically calculates totals and updates table status to OCCUPIED.
    """
    return await order_service.create_order(db, obj_in=obj_in, user_id=current_user.id)

@router.get("/", response_model=List[OrderRead])
async def list_orders(
    db: AsyncSessionDep,
    current_user: Any = Depends(get_current_active_user),
):
    """List all orders."""
    return await order_service.get_orders(db)

@router.get("/{id}", response_model=OrderRead)
async def get_order(
    db: AsyncSessionDep,
    id: int,
    current_user: Any = Depends(get_current_active_user),
):
    """Get detailed order information."""
    order = await order_service.get_order(db, id=id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.patch("/{id}/status", response_model=OrderRead)
async def update_order_status(
    db: AsyncSessionDep,
    id: int,
    status: OrderStatus,
    current_user: Any = Depends(get_current_active_user),
):
    """
    Update order status.
    If status is PAID or CANCELLED, the associated table will be marked as AVAILABLE.
    """
    order = await order_service.update_status(db, id=id, status=status)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

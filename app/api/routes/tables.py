from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Any

from app.api.dependencies.database import AsyncSessionDep
from app.api.dependencies.auth import get_current_active_user, RequirePermissions
from app.schemas.table import TableRead, TableCreate, TableUpdate
from app.services.table import table_service
from app.models.table import TableStatus

router = APIRouter()

@router.post("/", response_model=TableRead, status_code=status.HTTP_201_CREATED)
async def create_table(
    db: AsyncSessionDep,
    obj_in: TableCreate,
    current_user: Any = Depends(RequirePermissions(["manage_staff"])),
):
    """Create a new table (Admin only)."""
    return await table_service.create_table(db, obj_in=obj_in)

@router.get("/", response_model=List[TableRead])
async def list_tables(
    db: AsyncSessionDep,
    current_user: Any = Depends(get_current_active_user),
):
    """List all tables."""
    return await table_service.get_tables(db)

@router.patch("/{id}/status", response_model=TableRead)
async def update_table_status(
    db: AsyncSessionDep,
    id: int,
    status: TableStatus,
    current_user: Any = Depends(get_current_active_user),
):
    """Update a table status."""
    table = await table_service.update_table_status(db, id=id, status=status)
    if not table:
        raise HTTPException(status_code=404, detail="Table not found")
    return table

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_table(
    db: AsyncSessionDep,
    id: int,
    current_user: Any = Depends(RequirePermissions(["manage_staff"])),
):
    """Delete a table (Admin only)."""
    success = await table_service.delete_table(db, id=id)
    if not success:
        raise HTTPException(status_code=404, detail="Table not found")
    return None

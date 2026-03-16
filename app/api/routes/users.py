from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies.database import AsyncSessionDep
from app.api.dependencies.auth import CurrentUserDep, RequirePermissions
from app.models.user import User
from app.repositories.user import user_repo
from app.schemas.user import UserCreate, UserRead, UserWithRoles
from app.services.user import user_service

router = APIRouter()


@router.get("/", response_model=List[UserRead])
async def read_users(
    db: AsyncSessionDep,
    current_user: User = Depends(RequirePermissions(["manage_staff"])),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """Read all users. Requires manage_staff permission."""
    users = await user_repo.get_multi(db, skip=skip, limit=limit)
    return users


@router.post("/", response_model=UserRead)
async def create_user(
    db: AsyncSessionDep,
    user_in: UserCreate,
    current_user: User = Depends(RequirePermissions(["manage_staff"])),
) -> Any:
    """Create new user. Requires manage_staff permission."""
    user = await user_repo.get_by_email(db, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )
    user = await user_repo.get_by_username(db, username=user_in.username)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this username already exists in the system.",
        )
    
    user = await user_service.create(db, obj_in=user_in)
    return user


@router.get("/me", response_model=UserWithRoles)
async def read_user_me(
    current_user: User = CurrentUserDep,
) -> Any:
    """Get current user information."""
    return current_user

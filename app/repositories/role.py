from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.role import Role
from app.repositories.base import BaseRepository
from app.schemas.role import RoleBase


class RoleRepository(BaseRepository[Role, RoleBase, RoleBase]):
    async def get_by_name(self, db: AsyncSession, *, name: str) -> Optional[Role]:
        result = await db.execute(
            select(Role)
            .options(selectinload(Role.permissions))
            .filter(Role.name == name)
        )
        return result.scalars().first()


role_repo = RoleRepository(Role)

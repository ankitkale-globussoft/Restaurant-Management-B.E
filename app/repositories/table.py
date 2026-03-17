from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.models.table import Table
from app.repositories.base import BaseRepository
from app.schemas.table import TableUpdate

class TableRepository(BaseRepository[Table, TableUpdate, TableUpdate]):
    async def get_by_number(self, db: AsyncSession, table_number: str) -> Optional[Table]:
        result = await db.execute(select(Table).filter(Table.table_number == table_number))
        return result.scalars().first()

table_repo = TableRepository(Table)

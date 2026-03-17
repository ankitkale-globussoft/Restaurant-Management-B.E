from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.repositories.table import table_repo
from app.models.table import Table, TableStatus
from app.schemas.table import TableCreate, TableUpdate

class TableService:
    async def create_table(self, db: AsyncSession, obj_in: TableCreate) -> Table:
        return await table_repo.create(db, obj_in=obj_in)

    async def get_tables(self, db: AsyncSession) -> List[Table]:
        return await table_repo.get_multi(db)

    async def update_table_status(self, db: AsyncSession, id: int, status: TableStatus) -> Optional[Table]:
        db_obj = await table_repo.get(db, id=id)
        if not db_obj:
            return None
        return await table_repo.update(db, db_obj=db_obj, obj_in={"status": status})

    async def delete_table(self, db: AsyncSession, id: int) -> bool:
        db_obj = await table_repo.get(db, id=id)
        if not db_obj:
            return False
        await table_repo.remove(db, id=id)
        return True

table_service = TableService()

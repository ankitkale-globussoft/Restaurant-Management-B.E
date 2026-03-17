from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any, Dict, List

from app.repositories.sync import sync_repo
from app.models.sync import SyncEvent

class SyncService:
    async def log_event(
        self, 
        db: AsyncSession, 
        entity_type: str, 
        entity_id: int, 
        operation: str, 
        payload: Dict[str, Any] = None
    ) -> SyncEvent:
        db_obj = SyncEvent(
            entity_type=entity_type,
            entity_id=entity_id,
            operation=operation,
            payload=payload
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get_pending_sync(self, db: AsyncSession, limit: int = 100) -> List[SyncEvent]:
        return await sync_repo.get_unsynced(db, limit=limit)

    async def complete_sync(self, db: AsyncSession, event_ids: List[int]):
        await sync_repo.mark_as_synced(db, event_ids)

sync_service = SyncService()

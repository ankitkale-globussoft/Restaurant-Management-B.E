from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.models.sync import SyncEvent
from app.repositories.base import BaseRepository

class SyncRepository(BaseRepository[SyncEvent, None, None]):
    async def get_unsynced(self, db: AsyncSession, limit: int = 100) -> List[SyncEvent]:
        result = await db.execute(
            select(SyncEvent)
            .filter(SyncEvent.synced == False)
            .order_by(SyncEvent.created_at.asc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def mark_as_synced(self, db: AsyncSession, event_ids: List[int]):
        # Batch update logic
        result = await db.execute(
            select(SyncEvent).filter(SyncEvent.id.in_(event_ids))
        )
        events = result.scalars().all()
        for event in events:
            event.synced = True
        await db.commit()

sync_repo = SyncRepository(SyncEvent)

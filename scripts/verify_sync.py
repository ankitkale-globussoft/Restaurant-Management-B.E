import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# Load env for DB URL
load_dotenv()
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./test.db")

from app.core.settings import settings
from app.services.sync import sync_service
from app.models.base import Base

async def verify_sync():
    db_url = os.getenv("DATABASE_URL", settings.SQLITE_DB_PATH)
    engine = create_async_engine(db_url)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as db:
        print("--- Logging a Sync Event ---")
        event = await sync_service.log_event(
            db, 
            entity_type="ORDER", 
            entity_id=123, 
            operation="CREATE", 
            payload={"total": 50.0, "items": 2}
        )
        print(f"Logged Event ID: {event.id}, Entity: {event.entity_type}, Operation: {event.operation}")

        print("--- Fetching Unsynced Events ---")
        pending = await sync_service.get_pending_sync(db)
        print(f"Pending Events Count: {len(pending)}")
        for e in pending:
            print(f" - Event {e.id}: {e.entity_type} {e.operation} (Synced: {e.synced})")

        print("--- Marking as Synced ---")
        await sync_service.complete_sync(db, [event.id])
        
        # Verify again
        pending_after = await sync_service.get_pending_sync(db)
        print(f"Pending Events Count after sync: {len(pending_after)}")
        
        if event.id not in [e.id for e in pending_after]:
            print("SUCCESS: Sync event flow verified!")
        else:
            print("FAILURE: Sync event not cleared from pending list.")

    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(verify_sync())

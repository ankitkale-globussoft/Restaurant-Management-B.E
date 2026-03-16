from fastapi import APIRouter
from sqlalchemy import text
from app.api.dependencies.database import AsyncSessionDep
from app.core.logging import logger

router = APIRouter()

@router.get("/health", tags=["system"])
async def health_check(session: AsyncSessionDep):
    """
    Check the health of the application and the database.
    """
    try:
        # Simple query to verify DB connection
        await session.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "error"

    return {
        "status": "ok",
        "database": db_status
    }

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.settings import settings
from app.core.logging import logger

# By default use PostgreSQL if configured, otherwise fallback to SQLite
DB_URL = settings.SQLALCHEMY_DATABASE_URI or settings.SQLITE_DB_PATH
if DB_URL == settings.SQLITE_DB_PATH:
    logger.info("Using SQLite for local development.")
else:
    logger.info("Connecting to PostgreSQL database.")

engine = create_async_engine(
    str(DB_URL),
    echo=False,  # Set to True for verbose SQL logging
    future=True,
    # Additional settings for production
    pool_pre_ping=True,
)

async_session_maker = async_sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for providing a database session."""
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()

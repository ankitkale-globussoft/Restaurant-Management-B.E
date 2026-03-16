from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

# Reusable FastAPI dependency
AsyncSessionDep = Annotated[AsyncSession, Depends(get_db)]

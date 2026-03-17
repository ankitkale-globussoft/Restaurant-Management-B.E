from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.models.restaurant import RestaurantSettings
from app.repositories.base import BaseRepository
from app.schemas.restaurant import RestaurantSettingsUpdate


class RestaurantRepository(BaseRepository[RestaurantSettings, RestaurantSettingsUpdate, RestaurantSettingsUpdate]):
    async def get_first(self, db: AsyncSession) -> Optional[RestaurantSettings]:
        result = await db.execute(select(RestaurantSettings))
        return result.scalars().first()


restaurant_repo = RestaurantRepository(RestaurantSettings)
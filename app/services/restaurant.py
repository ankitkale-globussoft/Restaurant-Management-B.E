from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.restaurant import restaurant_repo
from app.schemas.restaurant import RestaurantSettingsUpdate
from app.models.restaurant import RestaurantSettings

class RestaurantService:
    async def get_settings(self, db: AsyncSession) -> RestaurantSettings:
        settings = await restaurant_repo.get_first(db)
        if not settings:
            # Create default if not exists
            settings = RestaurantSettings(
                restaurant_name="Default Restaurant",
                address="Default Address",
                currency="USD"
            )
            db.add(settings)
            await db.commit()
            await db.refresh(settings)
        return settings

    async def update_settings(self, db: AsyncSession, obj_in: RestaurantSettingsUpdate) -> RestaurantSettings:
        settings = await self.get_settings(db)
        return await restaurant_repo.update(db, db_obj=settings, obj_in=obj_in)

restaurant_service = RestaurantService()

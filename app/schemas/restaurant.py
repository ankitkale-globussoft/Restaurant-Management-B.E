from datetime import datetime
from pydantic import BaseModel, ConfigDict

class RestaurantSettingsBase(BaseModel):
    restaurant_name: str
    address: str | None = None
    phone: str | None = None
    tax_percentage: float = 0.0
    currency: str = "USD"
    invoice_prefix: str = "INV"
    timezone: str = "UTC"

class RestaurantSettingsUpdate(RestaurantSettingsBase):
    restaurant_name: str | None = None

class RestaurantSettingsRead(RestaurantSettingsBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

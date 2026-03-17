from pydantic import BaseModel, ConfigDict
from typing import List, Optional

# --- Addon Schemas ---
class AddonBase(BaseModel):
    name: str
    price: float

class AddonCreate(AddonBase):
    pass

class AddonUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None

class AddonRead(AddonBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# --- MenuItemVariant Schemas ---
class MenuItemVariantBase(BaseModel):
    name: str
    price_modifier: float = 0.0

class MenuItemVariantCreate(MenuItemVariantBase):
    pass

class MenuItemVariantUpdate(BaseModel):
    name: Optional[str] = None
    price_modifier: Optional[float] = None

class MenuItemVariantRead(MenuItemVariantBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# --- MenuItem Schemas ---
class MenuItemBase(BaseModel):
    name: str
    description: Optional[str] = None
    base_price: float
    is_active: bool = True

class MenuItemCreate(MenuItemBase):
    category_id: int
    addon_ids: List[int] = []

class MenuItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    base_price: Optional[float] = None
    is_active: Optional[bool] = None
    category_id: Optional[int] = None
    addon_ids: Optional[List[int]] = None

class MenuItemRead(MenuItemBase):
    id: int
    category_id: int
    variants: List[MenuItemVariantRead] = []
    addons: List[AddonRead] = []
    model_config = ConfigDict(from_attributes=True)

# --- Category Schemas ---
class CategoryBase(BaseModel):
    name: str
    display_order: int = 0
    is_active: bool = True

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    display_order: Optional[int] = None
    is_active: Optional[bool] = None

class CategoryRead(CategoryBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class CategoryWithItems(CategoryRead):
    items: List[MenuItemRead] = []

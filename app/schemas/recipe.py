from pydantic import BaseModel
from typing import Optional, List

class RecipeItemBase(BaseModel):
    ingredient_id: int
    quantity_required: float

class RecipeItemLink(RecipeItemBase):
    pass

class RecipeItemUpdate(BaseModel):
    quantity_required: float

class RecipeItemRead(RecipeItemBase):
    id: int
    menu_item_id: int
    ingredient_name: Optional[str] = None
    unit: Optional[str] = None

    class Config:
        from_attributes = True

class MenuItemRecipeRead(BaseModel):
    menu_item_id: int
    menu_item_name: str
    ingredients: List[RecipeItemRead]

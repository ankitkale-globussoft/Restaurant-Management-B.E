from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime

# --- Ingredient ---
class IngredientBase(BaseModel):
    name: str
    unit: str
    minimum_stock: float = 0.0

class IngredientCreate(IngredientBase):
    pass

class IngredientRead(IngredientBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# --- Stock ---
class StockBase(BaseModel):
    ingredient_id: int
    quantity: float

class StockUpdate(BaseModel):
    quantity: float

class StockRead(StockBase):
    model_config = ConfigDict(from_attributes=True)

# --- StockTransaction ---
class StockTransactionBase(BaseModel):
    ingredient_id: int
    change: float
    reason: str

class StockTransactionRead(StockTransactionBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

# --- Composite Ingredient with Stock ---
class IngredientWithStock(IngredientRead):
    stock_quantity: Optional[float] = None

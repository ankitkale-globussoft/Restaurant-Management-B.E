from pydantic import BaseModel, ConfigDict
from typing import Optional
from app.models.table import TableStatus

class TableBase(BaseModel):
    table_number: str
    capacity: int = 2
    status: TableStatus = TableStatus.AVAILABLE

class TableCreate(TableBase):
    pass

class TableUpdate(BaseModel):
    table_number: Optional[str] = None
    capacity: Optional[int] = None
    status: Optional[TableStatus] = None

class TableRead(TableBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

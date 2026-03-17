from pydantic import BaseModel
from datetime import datetime
from typing import Any, Dict, Optional

class SyncEventBase(BaseModel):
    entity_type: str
    entity_id: int
    operation: str
    payload: Optional[Dict[str, Any]] = None

class SyncEventCreate(SyncEventBase):
    pass

class SyncEventUpdate(BaseModel):
    synced: bool

class SyncEventRead(SyncEventBase):
    id: int
    created_at: datetime
    synced: bool

    class Config:
        from_attributes = True

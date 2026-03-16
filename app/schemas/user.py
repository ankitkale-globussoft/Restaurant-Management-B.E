from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr

from app.schemas.role import RoleRead

class UserBase(BaseModel):
    username: str
    email: EmailStr
    is_active: bool = True

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: str | None = None
    email: EmailStr | None = None
    password: str | None = None
    is_active: bool | None = None

class UserRead(UserBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class UserWithRoles(UserRead):
    roles: list[RoleRead] = []

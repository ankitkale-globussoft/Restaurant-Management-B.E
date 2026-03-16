from pydantic import BaseModel, ConfigDict

class PermissionBase(BaseModel):
    name: str
    description: str | None = None

class PermissionRead(PermissionBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class RoleBase(BaseModel):
    name: str
    description: str | None = None

class RoleRead(RoleBase):
    id: int
    permissions: list[PermissionRead] = []
    model_config = ConfigDict(from_attributes=True)

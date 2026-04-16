from pydantic import BaseModel

class RoleBase(BaseModel):
    name: str

class RoleCreate(RoleBase):
    pass

class RoleAssign(BaseModel):
    user_id: str
    role_name: str

class RoleResponse(RoleBase):
    id: str

    class Config:
        from_attributes = True

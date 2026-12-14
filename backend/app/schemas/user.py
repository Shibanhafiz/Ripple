from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    role: Optional[str] = "citizen"
class UserLogin(BaseModel):
    email: EmailStr
    password: str
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
class UserOut(BaseModel):
    id: int
    email: str
    full_name: Optional[str] = None
    role: Optional[str] = None
    is_active: bool
    @field_validator("role", mode="before")
    @classmethod
    def _role_name(cls, v):
        return getattr(v, "name", v)
    class Config:
        from_attributes = True

from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from ..models.user import UserRole


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    message: str
    user_id: UUID
    role: UserRole


class LogoutResponse(BaseModel):
    message: str
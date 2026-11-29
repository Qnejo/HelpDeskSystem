from pydantic import Field, EmailStr, BaseModel

from app.models.user import UserRole


class UserForm(BaseModel):
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)
    role: UserRole = UserRole.USER
    is_active: bool = True


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., max_length=128)

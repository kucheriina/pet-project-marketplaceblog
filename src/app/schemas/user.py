from pydantic import BaseModel, EmailStr, Field, constr, ConfigDict
from typing import Optional

PhoneStr = constr(pattern=r'^(?:\d+|\+7\d{10})$')


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    phone_number: PhoneStr
    name: constr(pattern=r'^[A-Za-zА-Яа-яЁё\s]+$', min_length=2, max_length=100)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "ivan@example.com",
                "phone_number": "+71234567890",
                "name": "Иван Иванов",
                "password": "secret123"
            }
        }
    )


class UserRead(BaseModel):
    id: int
    email: EmailStr
    phone_number: Optional[PhoneStr]
    name: str

    model_config = ConfigDict(from_attributes=True)


class UserEdit(BaseModel):
    email: Optional[EmailStr] = None
    phone_number: Optional[PhoneStr] = None
    name: Optional[constr(pattern=r'^[A-Za-zА-Яа-яЁё\s]+$', min_length=2, max_length=100)] = None


class UserChangePassword(BaseModel):
    old_password: str = Field(..., min_length=6, max_length=20)
    new_password: str = Field(..., min_length=6, max_length=20)

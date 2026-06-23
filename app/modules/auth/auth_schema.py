from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
    field_serializer
    )
from datetime import datetime
class UserBase(BaseModel):
    email:EmailStr
    name:str
    mobile:str

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, examples=["password123"])
    @field_validator("password")
    @classmethod
    def password_must_have_number(cls, password):
        if not any(char.isdigit() for char in password):
            raise ValueError("Password must contain at least one number")
        return password.strip()
    
    @field_validator("name")
    @classmethod
    def name_must_be_alpha(cls, name):
        if not name.replace(" ", "").isalpha():
            raise ValueError("Name must contain only letters")
        return name.strip()
    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls,mobile):
        mobile = mobile.strip()
        if not mobile.isdigit():
            raise ValueError("Mobile must contain only digits")
        if len(mobile) != 10:
            raise ValueError("Mobile must be 10 digits")
        return mobile
   
class UserLogin(BaseModel):
    email:EmailStr
    password:str = Field(...,min_length=6,examples=["password123"])

class UserResponse(BaseModel):
    id: int
    uuid: str
    name: str
    email: str
    mobile: str
    avatar: str | None = None
    created_at: datetime
    updated_at:datetime
    @field_serializer("created_at", "updated_at")
    def serialize_datetime(self, value: datetime) -> str:
        return value.strftime("%Y-%m-%d %H:%M:%S")
    model_config = {
        "from_attributes": True
    }
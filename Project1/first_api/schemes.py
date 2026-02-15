#----------------------------------------
#Pydantic‑модели (схемы данных)
#----------------------------------------

from uuid import UUID
from pydantic import BaseModel, Field, EmailStr

class UserCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=20)
    email: EmailStr

class UserRegister(UserCreate):
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    id: UUID
    name: str
    email: EmailStr

    class Config:
        from_attributes = True
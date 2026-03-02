from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

class UserBase(BaseModel):
    id: UUID
    name: str = Field(max_length=50, min_length=2)
    email: EmailStr
    phone: str = Field(max_length=14, min_length=11)

class UserResponse(BaseModel):
    id: UUID
    name: str
    phone: str

class UserCreate(BaseModel):
    name: str = Field(max_length=50, min_length=2)
    email: EmailStr
    phone: str = Field(max_length=14, min_length=11)


class PostBase(BaseModel):
    title: str = Field(..., max_length=200, min_length=1)
    content: str

class PostCreate(PostBase):
    user_id: UUID

class PostResponse(PostBase):
    id: UUID
    create_at: datetime
    user_id: UUID
    author: UserResponse = None

    class Config:
        from_attributes = True
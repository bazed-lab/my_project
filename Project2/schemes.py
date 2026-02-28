from pydantic import BaseModel, EmailStr
from pydantic_settings import BaseSettings
from uuid import UUID

# ----- Настройки -----
class RunConfig(BaseModel):
    host: str = "127.0.0.1"
    port: int = 8080

class ApiPrefix(BaseModel):
    prefix: str = "/api"

class Settings(BaseSettings):
    run: RunConfig = RunConfig()
    api: ApiPrefix = ApiPrefix()

    class Config:
        env_nested_delimiter = "__"

settings = Settings()

# ----- Схемы для пользователей -----
class UserBase(BaseModel):
    name: str                      # новое поле
    email: EmailStr
    is_active: bool = True

class UserCreate(UserBase):
    password: str

class UserResponse(BaseModel):
    id: UUID
    name: str
    email: EmailStr
    is_active: bool

    class Config:
        from_attributes = True

# ----- Схемы для книг -----
class BookBase(BaseModel):
    title: str
    pages: int
    author: str
    price: float

class BookCreate(BookBase):
    pass

class BookResponse(BookBase):
    id: UUID

    class Config:
        from_attributes = True
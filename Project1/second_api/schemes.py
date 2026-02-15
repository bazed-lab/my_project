from uuid import UUID
from pydantic import BaseModel

class User(BaseModel):
    id: UUID
    name: str
    email: str

    class Config:
        from_attributes = True
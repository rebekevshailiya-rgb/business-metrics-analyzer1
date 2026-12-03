from pydantic import Field
from src.schemas.common import Schema, PartialSchema


class ManagerCreate(Schema):
    username: str = Field(min_length=1, max_length=50, pattern=r'^[A-Za-z0-9_]+$')
    email: str = Field(max_length=100, pattern=r'^[^\s@]+@[^\s@]+\.[^\s@]+$')


class ManagerUpdate(PartialSchema):
    username: str | None = Field(default=None, min_length=1, max_length=50, pattern=r'^[A-Za-z0-9_]+$')
    email: str | None = Field(default=None, max_length=100, pattern=r'^[^\s@]+@[^\s@]+\.[^\s@]+$')


class ManagerRead(ManagerCreate):
    id: int

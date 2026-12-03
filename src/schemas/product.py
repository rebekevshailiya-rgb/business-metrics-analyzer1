from pydantic import Field
from src.schemas.common import Schema, PartialSchema, Money


class ProductCreate(Schema):
    name: str = Field(min_length=1, max_length=100)
    category_id: int = Field(gt=0, strict=True)
    price: Money
    description: str | None = Field(default=None, max_length=255)


class ProductUpdate(PartialSchema):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    category_id: int | None = Field(default=None, gt=0, strict=True)
    price: Money | None = None
    description: str | None = Field(default=None, max_length=255)


class ProductRead(ProductCreate):
    id: int

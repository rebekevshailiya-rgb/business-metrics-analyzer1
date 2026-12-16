from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict
class ProductCreate(BaseModel):
    name:str=Field(min_length=1,max_length=100)
    category:str=Field(min_length=1,max_length=50)
    price:Decimal=Field(ge=0,max_digits=10,decimal_places=2)
    description:str|None=Field(default=None,max_length=255)
class ProductRead(ProductCreate):
    model_config=ConfigDict(from_attributes=True)
    id:int

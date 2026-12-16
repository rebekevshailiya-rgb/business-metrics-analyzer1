from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, model_validator
class SaleCreate(BaseModel):
    sale_date: date
    month: str=Field(pattern=r'^\d{4}-(0[1-9]|1[0-2])$')
    revenue: Decimal=Field(gt=0,max_digits=12,decimal_places=2)
    cost: Decimal=Field(ge=0,max_digits=12,decimal_places=2)
    orders_count: int=Field(ge=1)
    manager_id: int=Field(gt=0)
    product_id: int=Field(gt=0)
    @model_validator(mode='after')
    def date_matches(self):
        if self.month!=self.sale_date.strftime('%Y-%m'): raise ValueError('month должен соответствовать sale_date')
        return self
class SaleUpdate(BaseModel):
    revenue: Decimal|None=Field(default=None,gt=0,max_digits=12,decimal_places=2)
    cost: Decimal|None=Field(default=None,ge=0,max_digits=12,decimal_places=2)
    orders_count: int|None=Field(default=None,ge=1)
    @model_validator(mode='after')
    def reject_nulls(self):
        if any(getattr(self,f) is None for f in self.model_fields_set): raise ValueError('null запрещён')
        return self
class SaleRead(SaleCreate):
    model_config=ConfigDict(from_attributes=True)
    id:int

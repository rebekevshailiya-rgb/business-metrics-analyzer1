from datetime import date
from pydantic import Field, field_validator, model_validator
from src.schemas.common import Schema, PartialSchema, Money, PositiveMoney, Month, checked_month


class SaleCreate(Schema):
    sale_date: date
    month: Month
    revenue: PositiveMoney
    cost: Money
    orders_count: int = Field(ge=1, strict=True)
    manager_id: int = Field(gt=0, strict=True)
    product_id: int = Field(gt=0, strict=True)

    @field_validator('month')
    @classmethod
    def check_month(cls, value):
        return checked_month(value)

    @model_validator(mode='after')
    def check_date(self):
        if self.month != self.sale_date.strftime('%Y-%m'):
            raise ValueError('month должен соответствовать sale_date')
        return self


class SaleUpdate(PartialSchema):
    revenue: PositiveMoney | None = None
    cost: Money | None = None
    orders_count: int | None = Field(default=None, ge=1, strict=True)


class SaleRead(SaleCreate):
    id: int


class SaleImport(Schema):
    month: Month
    sales: list[SaleCreate] = Field(min_length=1, max_length=1000)

    @field_validator('month')
    @classmethod
    def check_month(cls, value):
        return checked_month(value)

    @model_validator(mode='after')
    def same_period(self):
        if any(sale.month != self.month for sale in self.sales):
            raise ValueError('Все строки импорта должны относиться к одному периоду')
        return self

from decimal import Decimal
from typing import Literal
from pydantic import Field, field_validator
from src.schemas.common import Schema, Month, checked_month

MetricName = Literal['revenue', 'cost', 'avg_check', 'profitability']


class KpiCreate(Schema):
    period: Month
    metric_name: MetricName
    value: Decimal = Field(max_digits=16, decimal_places=4, allow_inf_nan=False)

    @field_validator('period')
    @classmethod
    def check_month(cls, value):
        return checked_month(value)


class KpiUpdate(Schema):
    value: Decimal = Field(max_digits=16, decimal_places=4, allow_inf_nan=False)


class KpiRead(KpiCreate):
    id: int

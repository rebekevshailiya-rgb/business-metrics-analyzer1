from typing import Annotated
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from src.domain.rules import validate_month
from src.domain.exceptions import ValidationError as DomainValidationError

Money = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=2, allow_inf_nan=False)]
PositiveMoney = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2, allow_inf_nan=False)]
Month = Annotated[str, Field(pattern=r'^[0-9]{4}-(0[1-9]|1[0-2])$')]


class Schema(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra='forbid', str_strip_whitespace=True)


class PartialSchema(Schema):
    @model_validator(mode='before')
    @classmethod
    def reject_null_fields(cls, data):
        if isinstance(data, dict):
            if not data:
                raise ValueError('Нужно передать хотя бы одно изменяемое поле')
            for key, value in data.items():
                if value is None and key != 'description':
                    raise ValueError(f'{key} не может быть null')
        return data


def checked_month(value: str):
    # Pydantic выдаёт ValueError как 422; доменный валидатор нужен и вне HTTP.
    try:
        return validate_month(value)
    except DomainValidationError as exc:
        raise ValueError(str(exc)) from exc

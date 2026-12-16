from decimal import Decimal
from pydantic import BaseModel,Field,ConfigDict
class KpiCreate(BaseModel):
    period:str=Field(pattern=r'^\d{4}-(0[1-9]|1[0-2])$')
    metric_name:str=Field(min_length=1,max_length=50)
    value:Decimal=Field(max_digits=16,decimal_places=4)
class KpiRead(KpiCreate):
    model_config=ConfigDict(from_attributes=True)
    id:int

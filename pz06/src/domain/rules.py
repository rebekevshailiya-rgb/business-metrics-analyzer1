import re
from src.domain.exceptions import ValidationError
def validate_month(month):
    if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',month):
        raise ValidationError('Месяц должен иметь формат YYYY-MM','month')
def validate_sale(revenue,cost,orders_count):
    for value,valid,field in [(revenue,revenue>0,'revenue'),(cost,cost>=0,'cost'),(orders_count,orders_count>=1,'orders_count')]:
        if not valid: raise ValidationError(f'Некорректное значение {field}',field)

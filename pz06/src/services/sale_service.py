from src.models import Sale
from src.schemas.sale import SaleRead
from src.domain.exceptions import NotFoundError,ValidationError
from src.domain.rules import validate_sale,validate_month
class SaleService:
    def __init__(self,uow): self.uow=uow
    def _get(self,id):
        sale=self.uow.sales.get(id)
        if sale is None: raise NotFoundError(f'Продажа {id} не найдена')
        return sale
    def create(self,data):
        with self.uow:
            if not self.uow.products.get(data.product_id): raise ValidationError('Товар не существует','product_id')
            manager=self.uow.managers.get(data.manager_id)
            if not manager or manager.role!='manager': raise ValidationError('Менеджер не существует','manager_id')
            validate_sale(data.revenue,data.cost,data.orders_count)
            sale=Sale(**data.model_dump(exclude={'month'}))
            self.uow.sales.add(sale)
            return SaleRead.model_validate(sale)
    def get(self,id):
        with self.uow: return SaleRead.model_validate(self._get(id))
    def list_by_month(self,month):
        validate_month(month)
        with self.uow: return [SaleRead.model_validate(s) for s in self.uow.sales.list_by_month(month)]
    def update(self,id,data):
        with self.uow:
            sale=self._get(id)
            for k,v in data.model_dump(exclude_unset=True).items(): setattr(sale,k,v)
            validate_sale(sale.revenue,sale.cost,sale.orders_count)
            return SaleRead.model_validate(sale)
    def delete(self,id):
        with self.uow: self._get(id); self.uow.sales.delete(id)

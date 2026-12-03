from src.models import Sale
from src.schemas.sale import SaleRead
from src.domain.exceptions import NotFoundError, ValidationError, ConflictError
from src.domain.rules import validate_sale, validate_month
from src.uow import UnitOfWork


class SaleService:
    def __init__(self, uow_factory=UnitOfWork):
        self.uow_factory = uow_factory

    @staticmethod
    def add_validated(uow, data, batch_id=None):
        validate_sale(data.revenue, data.cost, data.orders_count)
        if not uow.products.get(data.product_id):
            raise ValidationError('Товар не существует', 'product_id')
        if not uow.managers.get(data.manager_id):
            raise ValidationError('Менеджер не существует или имеет другую роль', 'manager_id')
        values = data.model_dump(exclude={'month'})
        sale = Sale(**values, import_batch_id=batch_id)
        uow.sales.add(sale)
        return sale

    def create(self, data):
        with self.uow_factory() as uow:
            sale = self.add_validated(uow, data)
            uow.flush()
            return SaleRead.model_validate(sale)

    def get(self, sale_id):
        with self.uow_factory() as uow:
            sale = self._get(uow, sale_id)
            return SaleRead.model_validate(sale)

    def list_by_month(self, month, limit=100, offset=0):
        validate_month(month)
        with self.uow_factory() as uow:
            return [SaleRead.model_validate(s) for s in uow.sales.list_by_month(month, limit, offset)]

    def update(self, sale_id, data):
        with self.uow_factory() as uow:
            sale = self._get(uow, sale_id)
            self._ensure_manual(sale)
            values = data.model_dump(exclude_unset=True)
            validate_sale(values.get('revenue', sale.revenue), values.get('cost', sale.cost),
                          values.get('orders_count', sale.orders_count))
            for field, value in values.items():
                setattr(sale, field, value)
            uow.flush()
            return SaleRead.model_validate(sale)

    def delete(self, sale_id):
        with self.uow_factory() as uow:
            sale = self._get(uow, sale_id)
            self._ensure_manual(sale)
            uow.sales.delete(sale_id)

    @staticmethod
    def _get(uow, sale_id):
        sale = uow.sales.get(sale_id)
        if sale is None:
            raise NotFoundError(f'Продажа {sale_id} не найдена')
        return sale

    @staticmethod
    def _ensure_manual(sale):
        if sale.import_batch_id is not None:
            raise ConflictError('Импортированная запись неизменяема: иначе повтор импорта потеряет смысл')

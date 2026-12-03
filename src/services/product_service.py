from src.models import Product
from src.schemas.product import ProductRead
from src.domain.exceptions import NotFoundError, ValidationError, ConflictError
from src.uow import UnitOfWork


class ProductService:
    def __init__(self, uow_factory=UnitOfWork):
        self.uow_factory = uow_factory

    def create(self, data):
        with self.uow_factory() as uow:
            self._category(uow, data.category_id)
            product = Product(**data.model_dump())
            uow.products.add(product)
            uow.flush()
            return ProductRead.model_validate(product)

    def get(self, product_id):
        with self.uow_factory() as uow:
            return ProductRead.model_validate(self._get(uow, product_id))

    def list(self, limit=100, offset=0):
        with self.uow_factory() as uow:
            return [ProductRead.model_validate(p) for p in uow.products.list(limit, offset)]

    def update(self, product_id, data):
        with self.uow_factory() as uow:
            product = self._get(uow, product_id)
            values = data.model_dump(exclude_unset=True)
            if 'category_id' in values:
                self._category(uow, values['category_id'])
            for field, value in values.items():
                setattr(product, field, value)
            uow.flush()
            return ProductRead.model_validate(product)

    def delete(self, product_id):
        with self.uow_factory() as uow:
            self._get(uow, product_id)
            if uow.sales.has_product(product_id):
                raise ConflictError('Нельзя удалить товар с продажами')
            uow.products.delete(product_id)

    @staticmethod
    def _category(uow, category_id):
        if not uow.products.category_exists(category_id):
            raise ValidationError('Категория не существует', 'category_id')

    @staticmethod
    def _get(uow, product_id):
        product = uow.products.get(product_id)
        if product is None:
            raise NotFoundError(f'Товар {product_id} не найден')
        return product

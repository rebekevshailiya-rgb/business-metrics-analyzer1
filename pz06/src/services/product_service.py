from src.models import Product
from src.schemas.product import ProductRead
from src.domain.exceptions import NotFoundError,ConflictError
class ProductService:
    def __init__(self,uow): self.uow=uow
    def _get(self,id):
        entity=self.uow.products.get(id)
        if entity is None: raise NotFoundError('Товар не найден')
        return entity
    def create(self,data):
        with self.uow:
            entity=Product(**data.model_dump()); self.uow.products.add(entity); return ProductRead.model_validate(entity)
    def get(self,id):
        with self.uow: return ProductRead.model_validate(self._get(id))
    def list(self):
        with self.uow: return [ProductRead.model_validate(e) for e in self.uow.products.list()]
    def update(self,id,data):
        with self.uow:
            entity=self._get(id)
            for k,v in data.model_dump().items(): setattr(entity,k,v)
            return ProductRead.model_validate(entity)
    def delete(self,id):
        with self.uow:
            self._get(id)
            if self.uow.sales.list_by_product(id): raise ConflictError('У товара есть продажи')
            self.uow.products.delete(id)

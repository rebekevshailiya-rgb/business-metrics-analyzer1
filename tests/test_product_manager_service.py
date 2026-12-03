from decimal import Decimal
import pytest
from src.services.product_service import ProductService
from src.services.manager_service import ManagerService
from src.services.sale_service import SaleService
from src.schemas.product import ProductCreate, ProductUpdate
from src.schemas.manager import ManagerCreate, ManagerUpdate
from src.domain.exceptions import ConflictError, NotFoundError, ValidationError


def test_product_crud_and_references(business, sale_data):
    service = ProductService(business[1])
    product = service.create(ProductCreate(name='Кофе', category_id=business[2]['category_id'], price='300', description='Арабика'))
    assert service.get(product.id).name == 'Кофе'
    assert service.update(product.id, ProductUpdate(price='350', description=None)).description is None
    assert len(service.list()) == 2
    with pytest.raises(ValidationError):
        service.update(product.id, ProductUpdate(category_id=999))
    service.delete(product.id)
    with pytest.raises(NotFoundError):
        service.get(product.id)
    SaleService(business[1]).create(sale_data)
    with pytest.raises(ConflictError):
        service.delete(business[2]['product_id'])


def test_manager_crud_duplicate_and_br07(business, sale_data):
    service = ManagerService(business[1])
    data = ManagerCreate(username='new_manager', email='new@example.test')
    manager = service.create(data)
    assert service.get(manager.id).username == 'new_manager'
    assert service.update(manager.id, ManagerUpdate(email='changed@example.test')).email == 'changed@example.test'
    with pytest.raises(ConflictError):
        service.create(data)
    assert len(service.list()) == 2
    service.delete(manager.id)
    with pytest.raises(NotFoundError):
        service.get(manager.id)
    SaleService(business[1]).create(sale_data)
    with pytest.raises(ConflictError, match='BR-07'):
        service.delete(business[2]['manager_id'])

from decimal import Decimal
import pytest
from sqlalchemy import select, func
from src.models import Product
from src.domain.exceptions import ConflictError


def test_uow_rolls_back_flushed_changes(business):
    factory, uow_factory, ids = business
    with pytest.raises(RuntimeError):
        with uow_factory() as uow:
            uow.products.add(Product(name='Будет отменено', price=Decimal('1'), category_id=ids['category_id']))
            uow.flush()
            raise RuntimeError('fail after flush')
    with factory() as session:
        assert session.scalar(select(func.count(Product.id))) == 1


def test_uow_rollback_on_commit_failure_and_reuse(business):
    factory, uow_factory, ids = business
    uow = uow_factory()
    with pytest.raises(ConflictError):
        with uow:
            uow.products.add(Product(name='Неверная ссылка', price=Decimal('1'), category_id=999))
    assert uow.session is None
    with uow:
        assert uow.products.get(ids['product_id']) is not None
    with factory() as session:
        assert session.scalar(select(func.count(Product.id))) == 1


def test_uow_nested_guard(business):
    uow = business[1]()
    with uow:
        with pytest.raises(RuntimeError):
            uow.__enter__()

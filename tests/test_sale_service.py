from decimal import Decimal
import pytest
from pydantic import ValidationError as InputError
from src.domain.exceptions import NotFoundError, ValidationError
from src.schemas.sale import SaleCreate, SaleUpdate
from src.services.sale_service import SaleService
from tests.fakes import FakeUnitOfWork


def test_unit_service_without_database(sale_data):
    state = {}
    service = SaleService(lambda: FakeUnitOfWork(state))
    sale = service.create(sale_data)
    assert sale.id == 1 and sale.revenue == Decimal('1500')
    assert service.get(1).month == '2026-01'
    assert len(service.list_by_month('2026-01')) == 1
    assert service.update(1, SaleUpdate(cost='1200')).cost == Decimal('1200')
    service.delete(1)
    with pytest.raises(NotFoundError):
        service.get(1)


@pytest.mark.parametrize('field,value', [('revenue','0'), ('revenue','-1'), ('cost','-1'),
    ('orders_count',0), ('orders_count',True), ('month','2026-1'), ('month','2026-02'),
    ('revenue','NaN'), ('revenue','1.001'), ('product_id',0)])
def test_input_validation(sale_data, field, value):
    data = sale_data.model_dump()
    data[field] = value
    with pytest.raises(InputError):
        SaleCreate(**data)


@pytest.mark.parametrize('field', ['revenue','cost','orders_count'])
def test_update_rejects_explicit_null(field):
    with pytest.raises(InputError):
        SaleUpdate(**{field: None})


def test_create_update_delete_in_database(business, sale_data):
    service = SaleService(business[1])
    sale = service.create(sale_data)
    assert service.get(sale.id).revenue == Decimal('1500')
    service.update(sale.id, SaleUpdate(revenue='1600', cost='900'))
    assert service.list_by_month('2026-01')[0].revenue == Decimal('1600')
    service.delete(sale.id)
    assert service.list_by_month('2026-01') == []


@pytest.mark.parametrize('field', ['product_id', 'manager_id'])
def test_missing_reference(business, sale_data, field):
    data = sale_data.model_copy(update={field: 999})
    with pytest.raises(ValidationError) as error:
        SaleService(business[1]).create(data)
    assert error.value.field == field


def test_domain_rule_and_update_use_final_state(business, sale_data):
    service = SaleService(business[1])
    with pytest.raises(ValidationError, match='двойную'):
        service.create(sale_data.model_copy(update={'cost':Decimal('3000.01')}))
    sale = service.create(sale_data)
    with pytest.raises(ValidationError):
        service.update(sale.id, SaleUpdate(revenue='100'))
    assert service.get(sale.id).revenue == Decimal('1500')
    assert service.update(sale.id, SaleUpdate(revenue='100', cost='50')).cost == Decimal('50')


def test_service_rejects_invalid_month(business):
    with pytest.raises(ValidationError):
        SaleService(business[1]).list_by_month('wrong')

from decimal import Decimal
import pytest
from sqlalchemy import select, func
from src.models import KpiMetric
from src.schemas.kpi import KpiCreate, KpiUpdate
from src.schemas.sale import SaleUpdate
from src.services.kpi_service import KpiService
from src.services.sale_service import SaleService
from src.domain.exceptions import ConflictError, ValidationError, NotFoundError


def test_kpi_calculation_and_upsert(business, sale_data):
    sale_service = SaleService(business[1])
    sale = sale_service.create(sale_data)
    service = KpiService(business[1])
    result = service.calculate_for_month('2026-01')
    assert result == dict(revenue=Decimal('1500.00'), cost=Decimal('1000.00'), avg_check=Decimal('300.00'), profitability=Decimal('33.33'))
    sale_service.update(sale.id, SaleUpdate(revenue='2000'))
    assert service.calculate_for_month('2026-01')['avg_check'] == Decimal('400')
    with business[0]() as session:
        assert session.scalar(select(func.count(KpiMetric.id))) == 4
    assert len(service.list_by_month('2026-01')) == 4


def test_kpi_empty_period_zero(business):
    result = KpiService(business[1]).calculate_for_month('2026-01')
    assert set(result.values()) == {Decimal('0.00')}


def test_kpi_crud_conflict_and_negative_rules(business):
    service = KpiService(business[1])
    data = KpiCreate(period='2026-01', metric_name='revenue', value='10')
    metric = service.create(data)
    assert service.get(metric.id).value == 10
    with pytest.raises(ConflictError):
        service.create(data)
    assert service.update(metric.id, KpiUpdate(value='11')).value == 11
    with pytest.raises(ValidationError):
        service.update(metric.id, KpiUpdate(value='-1'))
    negative = service.create(KpiCreate(period='2026-01', metric_name='profitability', value='-20'))
    assert negative.value == -20
    service.delete(metric.id)
    with pytest.raises(NotFoundError):
        service.get(metric.id)

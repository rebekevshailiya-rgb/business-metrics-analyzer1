from decimal import Decimal
import pytest
from sqlalchemy import select, func
from src.models import Sale, ImportBatch
from src.schemas.sale import SaleImport, SaleUpdate
from src.services.import_service import ImportService
from src.services.sale_service import SaleService
from src.domain.exceptions import ConflictError, ValidationError


def test_import_replay_and_changed_payload(business, sale_data):
    service = ImportService(business[1])
    payload = SaleImport(month='2026-01', sales=[sale_data])
    assert service.import_month(payload)['replayed'] is False
    assert service.import_month(payload)['replayed'] is True
    changed = SaleImport(month='2026-01', sales=[sale_data.model_copy(update={'revenue': Decimal('1501')})])
    with pytest.raises(ConflictError):
        service.import_month(changed)
    with business[0]() as session:
        assert session.scalar(select(func.count(Sale.id))) == 1
        assert session.scalar(select(func.count(ImportBatch.id))) == 1
        sale_id = session.scalar(select(Sale.id))
    with pytest.raises(ConflictError):
        SaleService(business[1]).delete(sale_id)
    with pytest.raises(ConflictError):
        SaleService(business[1]).update(sale_id, SaleUpdate(cost='900'))


def test_import_rolls_back_all_rows_and_batch(business, sale_data):
    second = sale_data.model_copy(update={'product_id': 999})
    with pytest.raises(ValidationError):
        ImportService(business[1]).import_month(SaleImport(month='2026-01', sales=[sale_data, second]))
    with business[0]() as session:
        assert session.scalar(select(func.count(Sale.id))) == 0
        assert session.scalar(select(func.count(ImportBatch.id))) == 0


def test_import_order_and_decimal_format_are_canonical(business, sale_data):
    other = sale_data.model_copy(update={'revenue':Decimal('1700.00')})
    service = ImportService(business[1])
    service.import_month(SaleImport(month='2026-01', sales=[sale_data, other]))
    same = sale_data.model_copy(update={'revenue':Decimal('1500')})
    assert service.import_month(SaleImport(month='2026-01', sales=[other, same]))['replayed']

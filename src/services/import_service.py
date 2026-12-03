import hashlib
import json
from src.models import ImportBatch
from src.services.sale_service import SaleService
from src.domain.exceptions import ConflictError
from src.uow import UnitOfWork


class ImportService:
    def __init__(self, uow_factory=UnitOfWork):
        self.uow_factory = uow_factory

    def import_month(self, data):
        rows = []
        for sale in data.sales:
            values = sale.model_dump(mode='json')
            values['revenue'] = format(sale.revenue, '.2f')
            values['cost'] = format(sale.cost, '.2f')
            rows.append(json.dumps(values, sort_keys=True, ensure_ascii=False))
        digest = hashlib.sha256('\n'.join(sorted(rows)).encode()).hexdigest()
        with self.uow_factory() as uow:
            existing = uow.imports.get_by_month(data.month)
            if existing:
                if existing.digest != digest:
                    raise ConflictError('За этот период уже импортирован другой набор данных')
                return {'period': data.month, 'rows': existing.row_count, 'replayed': True}
            batch = ImportBatch(period=data.month, digest=digest, row_count=len(data.sales))
            uow.imports.add(batch)
            uow.flush()
            for sale in data.sales:
                SaleService.add_validated(uow, sale, batch.id)
            return {'period': data.month, 'rows': len(data.sales), 'replayed': False}

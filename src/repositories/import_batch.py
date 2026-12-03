from sqlalchemy import select
from src.models import ImportBatch
from src.repositories.base import SqlRepository


class SqlImportRepository(SqlRepository[ImportBatch]):
    model = ImportBatch

    def get_by_month(self, month):
        return self.session.scalar(select(ImportBatch).where(ImportBatch.period == month))

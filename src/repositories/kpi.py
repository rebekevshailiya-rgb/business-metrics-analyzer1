from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.dialects.postgresql import insert as pg_insert
from src.models import KpiMetric, MetricSetting
from src.repositories.base import SqlRepository
from src.domain.rules import FORMULAS


class SqlKpiRepository(SqlRepository[KpiMetric]):
    model = KpiMetric

    def _insert(self, model):
        dialect = self.session.bind.dialect.name
        if dialect == 'sqlite':
            return sqlite_insert(model)
        if dialect == 'postgresql':
            return pg_insert(model)
        raise NotImplementedError('ПЗ проверено на SQLite; upsert поддерживает также PostgreSQL')

    def prepare_setting(self, name):
        statement = self._insert(MetricSetting).values(metric_name=name, formula=FORMULAS[name], is_active=True)
        self.session.execute(statement.on_conflict_do_nothing(index_elements=['metric_name']))

    def upsert(self, month, name, value):
        self.prepare_setting(name)
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        statement = self._insert(KpiMetric).values(period=month, metric_name=name, value=value, calculated_at=now)
        self.session.execute(statement.on_conflict_do_update(index_elements=['period', 'metric_name'],
            set_={'value': statement.excluded.value, 'calculated_at': now}))

    def list_by_month(self, month):
        return list(self.session.scalars(select(KpiMetric).where(KpiMetric.period == month).order_by(KpiMetric.metric_name)))

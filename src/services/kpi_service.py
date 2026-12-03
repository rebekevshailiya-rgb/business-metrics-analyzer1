from src.models import KpiMetric
from src.schemas.kpi import KpiRead
from src.domain.exceptions import NotFoundError, ValidationError
from src.domain.rules import calculate_metrics, validate_month
from src.uow import UnitOfWork


class KpiService:
    def __init__(self, uow_factory=UnitOfWork):
        self.uow_factory = uow_factory

    def calculate_for_month(self, month):
        validate_month(month)
        with self.uow_factory() as uow:
            metrics = calculate_metrics(*uow.sales.totals(month))
            for name, value in metrics.items():
                uow.kpi.upsert(month, name, value)
            return metrics

    def create(self, data):
        self._value(data.metric_name, data.value)
        with self.uow_factory() as uow:
            uow.kpi.prepare_setting(data.metric_name)
            metric = KpiMetric(**data.model_dump())
            uow.kpi.add(metric)
            uow.flush()
            return KpiRead.model_validate(metric)

    def get(self, metric_id):
        with self.uow_factory() as uow:
            return KpiRead.model_validate(self._get(uow, metric_id))

    def list_by_month(self, month):
        validate_month(month)
        with self.uow_factory() as uow:
            return [KpiRead.model_validate(m) for m in uow.kpi.list_by_month(month) if m.metric_name in ('revenue', 'cost', 'avg_check', 'profitability')]

    def update(self, metric_id, data):
        with self.uow_factory() as uow:
            metric = self._get(uow, metric_id)
            self._value(metric.metric_name, data.value)
            metric.value = data.value
            uow.flush()
            return KpiRead.model_validate(metric)

    def delete(self, metric_id):
        with self.uow_factory() as uow:
            self._get(uow, metric_id)
            uow.kpi.delete(metric_id)

    @staticmethod
    def _value(name, value):
        if name != 'profitability' and value < 0:
            raise ValidationError('Показатель не может быть отрицательным', 'value')

    @staticmethod
    def _get(uow, metric_id):
        metric = uow.kpi.get(metric_id)
        if metric is None:
            raise NotFoundError(f'Показатель {metric_id} не найден')
        return metric

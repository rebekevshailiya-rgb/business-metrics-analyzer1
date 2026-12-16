from decimal import Decimal
from src.models import Kpi
from src.schemas.kpi import KpiRead
from src.domain.rules import validate_month
from src.domain.exceptions import NotFoundError,ValidationError
FORMULAS={'revenue':'SUM(revenue)','cost':'SUM(cost)','profitability':'(revenue-cost)/revenue*100','avg_check':'revenue/orders_count'}
class KpiService:
    def __init__(self,uow): self.uow=uow
    def calculate_for_month(self,month):
        validate_month(month)
        with self.uow:
            r,c,n=self.uow.sales.totals(month)
            zero=Decimal('0.00')
            metrics={'revenue':r,'cost':c,'profitability':((r-c)/r*100).quantize(zero) if r else zero,'avg_check':(r/n).quantize(zero) if n else zero}
            for name,value in metrics.items():
                self.uow.kpi.ensure_setting(name,FORMULAS[name])
                self.uow.kpi.upsert(Kpi(period=month,metric_name=name,value=value))
            return metrics
    def _get(self,id):
        e=self.uow.kpi.get(id)
        if not e: raise NotFoundError('KPI не найден')
        return e
    def create(self,data):
        with self.uow:
            if not self.uow.kpi.setting(data.metric_name): raise ValidationError('Неизвестная метрика','metric_name')
            e=Kpi(**data.model_dump()); self.uow.kpi.add(e); return KpiRead.model_validate(e)
    def list(self):
        with self.uow: return [KpiRead.model_validate(e) for e in self.uow.kpi.list()]
    def get(self,id):
        with self.uow: return KpiRead.model_validate(self._get(id))
    def update(self,id,data):
        with self.uow:
            e=self._get(id)
            if not self.uow.kpi.setting(data.metric_name): raise ValidationError('Неизвестная метрика','metric_name')
            for k,v in data.model_dump().items(): setattr(e,k,v)
            return KpiRead.model_validate(e)
    def delete(self,id):
        with self.uow: self._get(id); self.uow.kpi.delete(id)

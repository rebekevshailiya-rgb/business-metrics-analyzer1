from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.sql import func
from .base import SqlRepository
from src.models import Kpi,MetricSetting
class SqlKpiRepository(SqlRepository):
    def __init__(self,session): super().__init__(session,Kpi)
    def ensure_setting(self,name,formula):
        if self.session.bind.dialect.name=='sqlite':
            self.session.execute(insert(MetricSetting).values(metric_name=name,formula=formula,is_active=True).on_conflict_do_nothing(index_elements=['metric_name']))
        elif not self.setting(name):
            self.session.add(MetricSetting(metric_name=name,formula=formula,is_active=True)); self.session.flush()
    def setting(self,name):
        return self.session.scalar(select(MetricSetting).where(MetricSetting.metric_name==name))
    def upsert(self,metric):
        if self.session.bind.dialect.name=='sqlite':
            self.session.execute(insert(Kpi).values(period=metric.period,metric_name=metric.metric_name,value=metric.value).on_conflict_do_update(index_elements=['period','metric_name'],set_={'value':metric.value,'calculated_at':func.now()}))
        else:
            existing=self.session.scalar(select(Kpi).where(Kpi.period==metric.period,Kpi.metric_name==metric.metric_name))
            if existing: existing.value=metric.value
            else: self.add(metric)

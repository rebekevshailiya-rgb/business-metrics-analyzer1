from src.models.user import User, Role
from src.models.product import Product, Category
from src.models.sale import Sale
from src.models.metric_setting import MetricSetting
from src.models.kpi import Kpi
from src.models.report import Report
from src.models.import_batch import ImportBatch
# В задании № 6 то же значение KPI названо KpiMetric; таблицу ПЗ № 5 сохраняем.
KpiMetric = Kpi
__all__ = ['User', 'Role', 'Product', 'Category', 'Sale', 'MetricSetting', 'Kpi', 'Report']

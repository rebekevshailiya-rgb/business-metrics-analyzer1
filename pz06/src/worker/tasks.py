from sqlalchemy.exc import OperationalError
from src.worker.celery_app import celery_app
from src.uow import UnitOfWork
from src.services.kpi_service import KpiService
@celery_app.task(bind=True,max_retries=3,default_retry_delay=10)
def recalculate_kpi(self,month):
    try:
        # The service alone owns the transaction; no nested UoW.
        return {k:str(v) for k,v in KpiService(UnitOfWork()).calculate_for_month(month).items()}
    except OperationalError as exc:
        raise self.retry(exc=exc)

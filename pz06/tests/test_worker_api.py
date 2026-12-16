from unittest.mock import patch,Mock
from fastapi.testclient import TestClient
from src.api.main_variant_a import app
from src.worker.tasks import recalculate_kpi
from src.worker.celery_app import celery_app
from src.services.sale_service import SaleService
from src.schemas.sale import SaleCreate
from test_services import payload
from sqlalchemy.exc import OperationalError
from celery.exceptions import Retry
import pytest
def test_worker_eager(uow):
    SaleService(uow).create(SaleCreate(**payload()))
    with patch('src.worker.tasks.UnitOfWork',return_value=uow):
        result=recalculate_kpi.apply(args=['2026-01'])
        assert result.successful() and result.result['profitability']=='40.00'
def test_worker_retry():
    error=OperationalError('sql',{},Exception('locked'))
    with patch('src.worker.tasks.KpiService') as service,patch.object(recalculate_kpi,'retry',side_effect=Retry()) as retry:
        service.return_value.calculate_for_month.side_effect=error
        with pytest.raises(Retry): recalculate_kpi.run('2026-01')
        retry.assert_called_once_with(exc=error)
def test_task_endpoints():
    c=TestClient(app)
    with patch('src.api.variant_a.recalculate_kpi.delay',return_value=Mock(id='task-123')):
        assert c.post('/kpi/recalculate/2026-01').json()=={'task_id':'task-123'}
        assert c.post('/kpi/recalculate/2026-13').status_code==422
    with patch.object(celery_app,'AsyncResult',return_value=Mock(status='SUCCESS',result={'revenue':'1000'},successful=lambda:True)):
        assert c.get('/tasks/task-123').json()['status']=='SUCCESS'

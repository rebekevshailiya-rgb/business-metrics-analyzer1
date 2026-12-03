from decimal import Decimal
import pytest
from sqlalchemy.exc import OperationalError
from src.domain.exceptions import ValidationError, ConflictError, NotFoundError
from src.worker.tasks import TaskStore, recalculate_kpi


async def test_background_task_transient_retry():
    count = 0

    class FlakyService:
        def __init__(self, factory): pass
        def calculate_for_month(self, month):
            nonlocal count
            count += 1
            if count < 3:
                raise OperationalError('select', {}, Exception('database is locked'))
            return {'revenue':Decimal('12.00')}

    store = TaskStore()
    task = store.create('2026-01')
    await recalculate_kpi(task['task_id'],'2026-01',store,None,retry_delay=0,service_factory=FlakyService)
    result = store.get(task['task_id'])
    assert result['status'] == 'SUCCESS' and result['attempts'] == 3
    assert result['result']['revenue'] == '12.00'


@pytest.mark.parametrize('error,expected_attempts', [
    (ValidationError('bad input'),1),
    (OperationalError('select',{},Exception('database is locked')),3),
    (OperationalError('select',{},Exception('no such table')),1),
    (RuntimeError('unexpected'),1),
])
async def test_background_failure_is_visible(error,expected_attempts):
    class BrokenService:
        def __init__(self, factory): pass
        def calculate_for_month(self, month): raise error
    store = TaskStore()
    task = store.create('2026-01')
    await recalculate_kpi(task['task_id'],'2026-01',store,None,retry_delay=0,service_factory=BrokenService)
    result = store.get(task['task_id'])
    assert result['status'] == 'FAILURE' and result['error']
    assert result['attempts'] == expected_attempts


def test_task_store_bounded_and_returns_copies():
    store = TaskStore(capacity=1)
    task = store.create('2026-01')
    task['status'] = 'changed outside'
    assert store.get(task['task_id'])['status'] == 'PENDING'
    with pytest.raises(ConflictError): store.create('2026-02')
    store.update(task['task_id'],status='SUCCESS')
    store.create('2026-02')
    with pytest.raises(NotFoundError): store.get(task['task_id'])

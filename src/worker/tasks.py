import asyncio
from copy import deepcopy
import logging
from threading import Lock
from uuid import uuid4
from sqlalchemy.exc import OperationalError
from src.domain.exceptions import DomainError, ConflictError, NotFoundError
from src.domain.rules import validate_month
from src.services.kpi_service import KpiService

logger = logging.getLogger(__name__)


class TaskStore:
    def __init__(self, capacity=1000):
        self.capacity = capacity
        self._items = {}
        self._lock = Lock()

    def create(self, month):
        validate_month(month)
        with self._lock:
            if len(self._items) >= self.capacity:
                completed = next((key for key, value in self._items.items() if value['status'] in ('SUCCESS', 'FAILURE')), None)
                if completed is None:
                    raise ConflictError('Очередь учебных задач заполнена')
                del self._items[completed]
            task_id = str(uuid4())
            self._items[task_id] = dict(task_id=task_id, month=month, status='PENDING', attempts=0, result=None, error=None)
            return deepcopy(self._items[task_id])

    def update(self, task_id, **values):
        with self._lock:
            self._items[task_id].update(values)

    def get(self, task_id):
        with self._lock:
            if task_id not in self._items:
                raise NotFoundError('Задача не найдена; после перезапуска статусы не сохраняются')
            return deepcopy(self._items[task_id])


def transient_database_error(error):
    message = str(error.orig).lower()
    return error.connection_invalidated or any(word in message for word in (
        'database is locked', 'database is busy', 'deadlock', 'could not serialize'))


async def recalculate_kpi(task_id, month, store, uow_factory, attempts=3, retry_delay=0.1, service_factory=KpiService):
    for number in range(1, attempts + 1):
        store.update(task_id, status='RUNNING', attempts=number)
        try:
            # Синхронная SQLAlchemy работает в потоке и получает свою UoW на каждую попытку.
            metrics = await asyncio.to_thread(service_factory(uow_factory).calculate_for_month, month)
            store.update(task_id, status='SUCCESS', result={key: str(value) for key, value in metrics.items()}, error=None)
            return
        except OperationalError as exc:
            if transient_database_error(exc) and number < attempts:
                await asyncio.sleep(retry_delay * 2 ** (number - 1))
                continue
            store.update(task_id, status='FAILURE', error='Ошибка доступа к БД; пересчёт не выполнен')
            logger.warning('Не удалось пересчитать KPI, task_id=%s', task_id)
            return
        except DomainError as exc:
            store.update(task_id, status='FAILURE', error=str(exc))
            return
        except Exception:
            logger.exception('Ошибка фонового пересчёта, task_id=%s', task_id)
            store.update(task_id, status='FAILURE', error='Внутренняя ошибка пересчёта')
            return

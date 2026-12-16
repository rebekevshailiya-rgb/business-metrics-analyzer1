from fastapi import APIRouter
from kombu.exceptions import OperationalError as BrokerError

from src.domain.exceptions import ExternalServiceError
from src.domain.rules import validate_month
from src.worker.celery_app import celery_app
from src.worker.tasks import recalculate_kpi

router = APIRouter(tags=["Фоновые задачи — вариант А"])


@router.post("/kpi/recalculate/{month}", status_code=202)
def recalculate(month: str):
    validate_month(month)
    try:
        task = recalculate_kpi.delay(month)
    except BrokerError as exc:
        raise ExternalServiceError("Брокер недоступен") from exc
    return {"task_id": task.id}


@router.get("/tasks/{task_id}")
def task_status(task_id: str):
    result = celery_app.AsyncResult(task_id)
    return {
        "status": result.status,
        "result": result.result if result.successful() else None,
    }

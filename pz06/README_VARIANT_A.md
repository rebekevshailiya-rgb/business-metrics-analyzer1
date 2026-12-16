# ПЗ № 6. Вариант А

Запускайте из pz06 в отдельном окружении Python 3.12.

## Локальный запуск (Mac / VS Code)
В активированном окружении общей части:
```bash
pip install -r requirements-variant-a.txt
python -m alembic upgrade head
python -m scripts.seed_data  # только на пустой БД
docker run -d --name bma-redis -p 127.0.0.1:6379:6379 redis:7-alpine
```

Терминал 1 (API):
```bash
source .venv/bin/activate
python -m uvicorn src.api.main_variant_a:app --reload
```
Терминал 2 (worker):
```bash
source .venv/bin/activate
python -m celery -A src.worker.celery_app:celery_app worker --pool=solo --loglevel=info
```
Терминал 3 (проверка):
```bash
source .venv/bin/activate
python -m scripts.demo_variant_a
python -m pytest -v tests/test_worker_api.py
```

В Swagger по адресу http://127.0.0.1:8000/docs появятся POST
/kpi/recalculate/{month} и GET /tasks/{task_id}.

Вместо локального запуска можно воспользоваться Docker Compose:
```bash
docker compose -f compose.variant_a.yaml up --build -d
docker compose -f compose.variant_a.yaml exec api python -m scripts.seed_data   # только на пустой БД
```
Docker Compose подготовлен, но в среде без Docker не запускался.

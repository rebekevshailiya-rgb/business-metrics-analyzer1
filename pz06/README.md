# ПЗ № 6. Общая часть и вариант А

Общая реализация и модуль Celery собраны из двух архивов Ильи. У Ильи и Александра один вариант А. Михаил использует FastAPI BackgroundTasks в своём репозитории.

Работайте из папки pz06. Здесь отдельная учебная база с шестью таблицами. Не подключайте к ней файл БД или окружение из ПЗ № 5.

## Запуск с Redis

При запущенном Docker выполните из pz06

~~~sh
docker compose -f compose.variant_a.yaml up --build -d
docker compose -f compose.variant_a.yaml exec api python -m scripts.seed_data
docker compose -f compose.variant_a.yaml exec api python -m scripts.demo_variant_a
~~~

Заполняйте только пустую базу один раз. В [Swagger](http://127.0.0.1:8000/docs) отправьте POST /kpi/recalculate/2026-01, затем GET /tasks/{task_id} с полученным идентификатором. Для остановки выполните docker compose -f compose.variant_a.yaml down.

## Локальная проверка без Redis

В отдельном окружении Python 3.12 выполните

~~~sh
python -m pip install -r requirements-variant-a.txt
python -m pytest -q --cov=src --cov-report=term-missing
python -m scripts.check_worker_memory
python -m scripts.benchmark_async
~~~

[Тесты](docs/services/team_tests.txt) · [Два пересчёта в памяти](docs/services/worker_run.txt) · [Замер I/O](docs/services/benchmark.txt)

Celery проверен с очередью в памяти. Стенд Docker Compose с Redis не запускался.

## Общая часть

FastAPI передаёт валидированные поля в сервис. Unit of Work открывает сессию для репозиториев и фиксирует или откатывает изменения. Через /sales, /products и /kpi доступны создание, чтение, изменение и удаление. POST /kpi/calculate/2026-01 обновляет четыре показателя по паре из месяца и имени метрики. GET /rates запускает конкурентную загрузку трёх курсов.

[Курсы валют](docs/services/rate_client.md) · [Конкурентные запросы](docs/services/async_vs_sync.md) · [Фоновые задачи](docs/services/background_tasks.md) · [Локальный запуск с Redis](README_VARIANT_A.md)

[Слайды с заметками](docs/services/PZ06_team.pptx) · [Текст выступления](docs/services/team_notes.md)

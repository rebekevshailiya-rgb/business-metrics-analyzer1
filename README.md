# Business Metrics Analyzer

## ПЗ № 6. Разработка бизнес-логики

[Общая часть и вариант А](pz06/README.md) · Celery + Redis. Запускайте из каталога pz06 в отдельном окружении.

[Общая презентация](pz06/docs/services/PZ06_team.pptx) · [Текст защиты](pz06/docs/services/team_notes.md) · [Отчёт pytest](pz06/docs/services/team_tests.txt)

Учебный проект по дисциплине «Проектирование и разработка бизнес-ориентированного программного обеспечения».
## Бизнес-задача
Расчёт и визуализация ключевых показателей эффективности (KPI) предприятия.
## Используемые технологии

- Python 3.10+
- pandas
- matplotlib
- Git
- GitHub
## Установка и запуск
```bash
python -m venv .venv
```
Для macOS/Linux:
```bash
source .venv/bin/activate
```
Для Windows:
```bash
.venv\Scripts\activate
```
Установка зависимостей:
```bash
pip install -r requirements.txt
```
Запуск:
```bash
python main.py
```
## Пример бизнес-задачи
Программа рассчитывается и выводит среднюю выручку предприятия за несколько месяцев и строит график динамики выручки, рассчитывает рентабельность по заданным доходам и затратам.
## Планируемые метрики
- выручка;
- средняя выручка;
- рентабельность;
- динамика KPI.
## Автор
Студент группы б1123-38.03.05ба1, Илья Ребекевша, Осипенко Елизавета


## Архитектура

[Документация архитектуры (ПЗ № 4)](docs/architecture/README.md)

## ПЗ № 5 — база данных

Общие материалы команды Михаила, Саши и Ильи. Презентация и текст выступления подготовлены для Михаила Логинова. [Схема и ER-диаграмма](docs/database/schema.md), [протокол 22 тестов](docs/database/test_results.txt), [результаты запросов](docs/database/query_results.json), [презентация с заметками](docs/database/pz05_presentation.pptx), [полный текст выступления](docs/database/speaker_notes.md), [контрольные вопросы](docs/database/control_questions.md).

Python 3.10+, SQLite 3.35+. Из корня проекта, в отдельном окружении:

```console
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-db.lock.txt
python -m alembic upgrade head
python scripts/seed_data.py
python scripts/demo_queries.py
python -m pytest -v
```

В VS Code откройте корневую папку и выберите Python из .venv. Пакеты requirements-db.lock.txt относятся к БД; старые зависимости консольного main.py сохранены в requirements.txt. Для запуска прежнего main.py также установите его зависимости.

Для повторного наполнения: `python scripts/reset_db.py --yes`, затем seed_data.py. Очистка удаляет учебные записи, сохраняя схему и ревизию. Полный `alembic downgrade base` удаляет таблицы и данные. Файлы БД и .env исключены из Git. PostgreSQL задаётся DATABASE_URL и требует отдельного драйвера; фактическая проверка выполнена на SQLite.

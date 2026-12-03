# Соответствие ПЗ № 6

| Пункт | Реализация и доказательство |
|---|---|
| 1. Исключения, схемы, CHECK | src/domain/exceptions.py, src/schemas/, миграция 0003, test_sale_service.py, test_migration_business_rules.py |
| 2. Repository и UoW | src/repositories/, src/uow.py, test_uow.py |
| 3. Сервисы и CRUD | SaleService, ProductService, ManagerService, KpiService, src/api/main.py, test_api.py |
| 4. Unit + integration | FakeUnitOfWork, SQLite StaticPool, полный протокол test_results.txt |
| 5. Промежуточная защита | Схема слоёв, HTTP-примеры и презентация |
| 6. httpx + retry | RateClient, respx-тесты, rate_client.md, live_rate_check.json |
| 7. KPI и upsert | KpiService, ON CONFLICT, test_kpi_service.py |
| BR-07 | Запрет удаления менеджера с продажами, test_product_manager_service.py |
| BR-08 | Журнал импорта и upsert KPI, test_import_service.py |
| 8. async | AsyncClient, gather, semaphore, test_async_rates.py, benchmark_results.json |
| 9. Вариант Б | BackgroundTasks, task_id, статусы, ограниченный retry, test_background_tasks.py |
| 10. Защита | Презентация на 9 слайдов, заметки и ответы на 12 вопросов |
| Домашняя часть | Ветка feature/business-logic; зависимости и .gitignore; полный исходный код и docs/services/ |

База ПЗ № 5 входит в ветку, потому что ПЗ № 6 расширяет её. main не изменяется до отдельного слияния Pull Request. Celery/Redis не добавлены, так как выбран вариант Б. Для отправки преподавателю используется ссылка на PR и test_results.txt с покрытием src.

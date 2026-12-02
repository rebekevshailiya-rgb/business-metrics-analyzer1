# Схема базы данных Business Metrics Analyzer

ПЗ № 5. Михаил Логинов, Б1123-38.03.05ба(1). Основа — задание преподавателя и требования собственного проекта. Это работающий учебный модуль БД; веб-интерфейс, авторизация и промышленное развёртывание из архитектуры ПЗ № 4 сюда не входят.

## 1. ER-диаграмма

![ER-диаграмма](er_diagram.png)

Редактируемое описание: [er_diagram.puml](er_diagram.puml). Шесть основных сущностей сохранены из задания. Роли и категории вынесены в справочники: всего восемь таблиц приложения. `alembic_version` является служебной таблицей миграций и в это число не включается.

Строка Sale хранит итоги партии продаж одного товара одним менеджером за дату. `orders_count` — число завершённых заказов этой партии, а не число строк в БД. Несколько партий за день допустимы. Запись хранит исторические суммы, поэтому изменение текущей цены товара не меняет выручку прошлых продаж.

## 2. Таблицы

### categories

| Колонка | Тип | Ограничения |
|---|---|---|
| id | INTEGER | PK, NOT NULL |
| name | VARCHAR(60) | NOT NULL, UNIQUE |

### kpi

| Колонка | Тип | Ограничения |
|---|---|---|
| id | INTEGER | PK, NOT NULL |
| period | VARCHAR(7) | NOT NULL |
| metric_name | VARCHAR(50) | NOT NULL, FK → metric_settings.metric_name |
| value | NUMERIC(16, 4) | NULL допустим |
| calculated_at | DATETIME | NOT NULL |

### metric_settings

| Колонка | Тип | Ограничения |
|---|---|---|
| id | INTEGER | PK, NOT NULL |
| metric_name | VARCHAR(50) | NOT NULL, UNIQUE |
| formula | TEXT | NOT NULL |
| is_active | BOOLEAN | NOT NULL |

### products

| Колонка | Тип | Ограничения |
|---|---|---|
| id | INTEGER | PK, NOT NULL |
| name | VARCHAR(100) | NOT NULL |
| category_id | INTEGER | NOT NULL, FK → categories.id |
| price | NUMERIC(12, 2) | NOT NULL |
| description | VARCHAR(255) | NULL допустим |

CHECK: price >= 0.

### reports

| Колонка | Тип | Ограничения |
|---|---|---|
| id | INTEGER | PK, NOT NULL |
| report_type | VARCHAR(30) | NOT NULL |
| period | VARCHAR(7) | NOT NULL |
| file_path | VARCHAR(255) | NOT NULL |
| created_by | INTEGER | NOT NULL, FK → users.id |
| created_at | DATETIME | NOT NULL |

### roles

| Колонка | Тип | Ограничения |
|---|---|---|
| id | INTEGER | PK, NOT NULL |
| name | VARCHAR(30) | NOT NULL, UNIQUE |

### sales

| Колонка | Тип | Ограничения |
|---|---|---|
| id | INTEGER | PK, NOT NULL |
| sale_date | DATE | NOT NULL |
| revenue | NUMERIC(12, 2) | NOT NULL |
| cost | NUMERIC(12, 2) | NOT NULL |
| orders_count | INTEGER | NOT NULL |
| manager_id | INTEGER | NOT NULL, FK → users.id |
| product_id | INTEGER | NOT NULL, FK → products.id |

CHECK: cost >= 0; orders_count > 0; revenue >= 0.

### users

| Колонка | Тип | Ограничения |
|---|---|---|
| id | INTEGER | PK, NOT NULL |
| username | VARCHAR(50) | NOT NULL, UNIQUE |
| email | VARCHAR(100) | NOT NULL, UNIQUE |
| password_hash | VARCHAR(255) | NOT NULL |
| role_id | INTEGER | NOT NULL, FK → roles.id |
| created_at | DATETIME | NOT NULL |

## 3. Связи

| Родитель | Дочерняя таблица | Тип | Ключ |
|---|---|---|---|
| roles | users | 1:N | users.role_id → roles.id |
| categories | products | 1:N | products.category_id → categories.id |
| users | sales | 1:N | sales.manager_id → users.id |
| products | sales | 1:N | sales.product_id → products.id |
| users | reports | 1:N | reports.created_by → users.id |
| metric_settings | kpi | 1:N | kpi.metric_name → metric_settings.metric_name |

Внешние ключи обязательны, удаление используемого справочника/пользователя ограничено RESTRICT. В SQLite проверка FK явно включается при каждом подключении. `relationship()` даёт переходы между объектами, а ForeignKey проверяет связь на уровне базы.

У KPI ограничение UNIQUE(period, metric_name): одна сохранённая метрика за период. Ссылка на metric_name корректна, поскольку поле уникально в metric_settings. Report хранит автора и период; прямая связь Report–Kpi или Sale–Product M:N для этого задания не требуется.

## 4. Нормализация и формулы

1НФ: у каждой строки есть PK, атрибуты атомарны, списки товаров и ролей в ячейках не хранятся. 2НФ: данные справочников отделены, нет частичной зависимости неключевых полей от части составного ключа. 3НФ: названия ролей и категорий не дублируются в пользователях/товарах. Месяц Sale вычисляется из sale_date через Python-свойство; отдельная колонка month не хранится. Запросы месяца используют диапазон дат, что сохраняет смысл примера PDF и не создаёт зависимости sale_date → month между хранимыми неключевыми полями.

Денежные поля — Decimal/Numeric. Выручка = SUM(revenue). Средний чек = SUM(revenue) / SUM(orders_count), а не AVG(revenue / orders_count). Рентабельность = (SUM(revenue) − SUM(cost)) / SUM(revenue) × 100%. При нулевом знаменателе значение None, в JSON null. Конверсия не рассчитывается: в исходной схеме нет числа посещений или всех закрытых сделок; её настройка сохранена неактивной, формула — документация, а не строка для eval.

SQLite использует динамическую типизацию; это учебный вариант. Для промышленной точности денежных вычислений и многопроцессной работы предусмотрена PostgreSQL из ПЗ № 4, но она в этом задании не запускалась.

## 5. Индексы и ограничения

Индексы sales.sale_date и sales(manager_id, sale_date) поддерживают выбор периода и отбор менеджера. UNIQUE для логина, email, роли, категории и metric_name предотвращает повтор справочников. CHECK запрещает отрицательные цены, выручку и затраты, а также orders_count ≤ 0. Индексы не доказывают выполнение SLA; нагрузочная проверка миллиона строк не проводилась.

## 6. Миграции

| Ревизия | Содержание | Проверка |
|---|---|---|
| 0001 | Создание 8 таблиц, ключей и индексов | upgrade и полный downgrade |
| 0002 | Добавление products.description | откат на заполненной БД и повторный upgrade |

Обе ревизии получены autogenerate и проверены вручную. Во второй сохранён нативный DROP COLUMN: он поддерживается SQLite ≥ 3.35 и позволяет не пересоздавать таблицу, на которую ссылаются продажи. Откат удаляет само поле description вместе с его значениями, но сохраняет товары и продажи. `alembic check` не нашёл расхождений с моделями. `create_all()` применяется только для изолированных тестов; рабочая схема создаётся миграциями.

## 7. Наполнение и результаты

Faker('ru_RU').seed_instance(42), random.Random(42), фиксированные исходные даты и версия зависимостей обеспечивают воспроизводимость. Порядок: роли/категории → пользователи/товары/настройки → продажи → KPI/отчёты. Весь seed выполняется одной транзакцией. Повтор в заполненную БД отклоняется; очистка требует scripts/reset_db.py --yes.

Создано 5 ролей, 5 категорий, 10 пользователей, 20 товаров, 500 записей продаж, 4 настройки, 18 KPI и 2 записи о тестовых отчётах. Учётные записи помечены TEST_ACCOUNT_DISABLED: это не реализация аутентификации. Пути demo/january.xlsx и demo/february.pdf иллюстративные; готовые файлы этих отчётов не генерируются в ПЗ № 5.

Январь 2026: 69 записей, 750 заказов, выручка 2 281 066,90 рубля, средний чек 3 041,42 рубля, рентабельность 31,47%. В [query_results.json](query_results.json) сохранены значения без округления и примеры JOIN/GROUP BY. Это синтетические данные, а не результаты торговой компании.

## 8. Проверка

Все 22 теста прошли. [Протокол pytest](test_results.txt), [JUnit XML](test_results.xml), [проверка миграций](migration_results.txt), [сводка](results_summary.json). Группы: запросы/периоды — 12, ограничения — 5, seed — 4, миграции — 1. Проверка seed сравнивает значения всех восьми таблиц после очистки и повторного наполнения. Полный цикл миграций включает откат второй ревизии после вставки 500 продаж и повторное применение.

## 9. Материалы для защиты

- [Презентация PowerPoint с заметками](pz05_presentation.pptx).
- [Полный текст выступления](speaker_notes.md) и [краткий план защиты](defense.md).
- [Ответы на 10 контрольных вопросов](control_questions.md).
- Презентация содержит 7 слайдов по этим же результатам; текст выступления находится в заметках каждого слайда.

Источники: предоставленное задание ПЗ № 5, SQLAlchemy 2.0 (https://docs.sqlalchemy.org/en/20/orm/quickstart.html), Alembic (https://alembic.sqlalchemy.org/en/latest/autogenerate.html), Faker (https://faker.readthedocs.io/). Фактические версии среды сохранены в results_summary.json и requirements-db.lock.txt.

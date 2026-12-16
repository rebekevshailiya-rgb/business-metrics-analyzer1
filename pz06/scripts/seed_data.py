import csv
import random
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from faker import Faker
from sqlalchemy import select, func
from src.database import SessionLocal
from src.models import User, Product, Sale, Kpi, MetricSetting, Report
from src.queries import get_kpi_dashboard

STAMP = datetime(2026, 7, 1, 12, 0)
def seed(session):
    if any(session.scalar(select(func.count()).select_from(t)) for t in (User, Product, Sale, Kpi, MetricSetting, Report)):
        raise RuntimeError('База не пуста. Используйте reset_db только для тестовой БД.')
    fake = Faker('ru_RU'); fake.seed_instance(42); rng = random.Random(42)
    roles = ['director'] + ['manager']*6 + ['analyst']*2 + ['admin']
    users = [User(username=fake.unique.user_name(), email=fake.unique.email(), password_hash='!disabled-demo-login', role=role, created_at=STAMP) for role in roles]
    catalog = {'Электроника':['Наушники','Мышь','Клавиатура','Колонка'], 'Одежда':['Футболка','Джинсы','Куртка','Свитер'], 'Продукты':['Кофе','Чай','Шоколад','Орехи'], 'Бытовая химия':['Гель','Мыло','Порошок','Спрей'], 'Книги':['Атлас','Роман','Учебник','Сборник']}
    products = [Product(name=name, category=category, price=Decimal(rng.randint(10000,1000000))/100, description=f'Тестовый товар: {name}') for category, names in catalog.items() for name in names]
    metrics = [MetricSetting(metric_name=n, formula=f, is_active=a) for n,f,a in [('revenue','SUM(revenue)',True),('profitability','(SUM(revenue)-SUM(cost))/SUM(revenue)*100',True),('avg_check','SUM(revenue)/SUM(orders_count)',True),('conversion','orders_count/visits*100',False)]]
    session.add_all(users+products+metrics); session.flush()
    for i in range(500):
        d = date(2026,1,1)+timedelta(days=rng.randrange(181)); p=rng.choice(products[0:]); orders=rng.randint(1,20)
        revenue=p.price*orders; cost=(revenue*Decimal(rng.randint(40,90))/100).quantize(Decimal('.01'))
        session.add(Sale(sale_date=d, revenue=revenue, cost=cost, orders_count=orders, product_id=p.id, manager_id=rng.choice(users[1:7]).id))
    session.flush()
    out=Path('output'); out.mkdir(exist_ok=True)
    for month in [f'2026-{m:02}' for m in range(1,7)]:
        k=get_kpi_dashboard(session,month)
        for name,key in [('revenue','total_revenue'),('profitability','profitability'),('avg_check','avg_check')]:
            session.add(Kpi(period=month, metric_name=name, value=k[key], calculated_at=STAMP))
        path=out/f'kpi_{month}.csv'
        with path.open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f); w.writerow(['metric','value']); w.writerows(k.items())
        session.add(Report(report_type='monthly_kpi',period=month,file_path=str(path),created_by=users[0].id,created_at=STAMP))
    session.commit()
    print('Создано: users=10, products=20, sales=500, metric_settings=4, kpi=18, reports=6')

if __name__ == '__main__':
    with SessionLocal() as session: seed(session)

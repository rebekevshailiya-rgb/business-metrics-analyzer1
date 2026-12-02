"""Тестовые данные по заданию. Фиксируем оба генератора и даты."""
from pathlib import Path
import sys
if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from datetime import date, datetime, timedelta
from decimal import Decimal
import json, random
from faker import Faker
from sqlalchemy import select, func
from src.database import SessionLocal
from src.models import Role, Category, User, Product, Sale, MetricSetting, Kpi, Report
from src.queries import get_kpi_dashboard

def seed_database(session, seed=42, sales_count=500):
    fake = Faker('ru_RU'); fake.seed_instance(seed)
    rng = random.Random(seed)
    fixed = datetime(2026, 1, 1, 9, 0)
    # Сначала справочники и пользователи, затем продажи с их внешними ключами.
    with session.begin():
        if session.scalar(select(func.count(User.id))):
            raise ValueError('База уже заполнена. Перед повтором запусти reset_db.py --yes')
        roles = [Role(name=n) for n in ['director', 'manager', 'analyst', 'admin', 'department_head']]
        categories = [Category(name=n) for n in ['Электроника', 'Одежда', 'Продукты', 'Бытовая химия', 'Книги']]
        session.add_all(roles+categories);session.flush()
        users = [User(username='loginov_mikhail' if i==0 else fake.unique.user_name(),
                      email='loginov@example.test' if i==0 else fake.unique.email(),
                      password_hash='TEST_ACCOUNT_DISABLED', role=roles[(i+1)%len(roles)],created_at=fixed)
                 for i in range(10)]
        catalog = [
            ('Наушники',0,150000,800000),('Футболка',1,70000,200000),('Кофе',2,30000,150000),('Средство для посуды',3,10000,50000),('Учебник Python',4,80000,250000),
            ('Клавиатура',0,100000,900000),('Джинсы',1,250000,1000000),('Чай',2,15000,100000),('Стиральный порошок',3,30000,200000),('Деловая литература',4,50000,180000),
            ('Мышь',0,50000,700000),('Куртка',1,500000,1800000),('Шоколад',2,8000,50000),('Мыло',3,5000,30000),('Роман',4,30000,120000),
            ('Монитор',0,1000000,4500000),('Свитер',1,150000,700000),('Крупа',2,5000,30000),('Чистящее средство',3,15000,80000),('Сборник рассказов',4,25000,100000)]
        products = [Product(name=name, category=categories[category],price=Decimal(rng.randint(low,high))/100)
                    for name,category,low,high in catalog]
        settings = [MetricSetting(metric_name=n,formula=f,is_active=active) for n,f,active in [
            ('revenue','SUM(revenue)',True),('avg_check','SUM(revenue)/SUM(orders_count)',True),
            ('profitability','(SUM(revenue)-SUM(cost))/SUM(revenue)*100',True),
            ('conversion','requires closed/won deals or visits definition',False)]]
        session.add_all(users+products+settings);session.flush()
        managers = [u for u in users if u.role.name=='manager']
        for i in range(sales_count):
            product = rng.choice(products)
            orders = rng.randint(1,20)
            revenue = product.price * orders * rng.randint(1,3)
            session.add(Sale(sale_date=date(2026,1,1)+timedelta(days=rng.randrange(180)),
                revenue=revenue,cost=(revenue*Decimal(rng.randint(40,90))/100).quantize(Decimal('0.01')),
                orders_count=orders,manager=rng.choice(managers),product=product))
        session.flush()
        for month in [f'2026-{i:02d}' for i in range(1,7)]:
            result=get_kpi_dashboard(session,month)
            for metric,key in [('revenue','total_revenue'),('avg_check','avg_check'),('profitability','profitability')]:
                session.add(Kpi(period=month,metric_name=metric,value=result[key],calculated_at=fixed))
        # Здесь записи о тестовых отчётах; формирование XLSX не входит в это ПЗ.
        session.add_all([Report(report_type='xlsx',period='2026-01',file_path='demo/january.xlsx',
                               creator=users[0],created_at=fixed),
                         Report(report_type='pdf',period='2026-02',file_path='demo/february.pdf',
                               creator=users[0],created_at=fixed)])
    return {'roles':5,'categories':5,'users':10,'products':20,'sales':sales_count,'metric_settings':4,'kpi':18,'reports':2}

def main():
    with SessionLocal() as session:
        print(json.dumps(seed_database(session),ensure_ascii=False,indent=2))

if __name__=='__main__':main()

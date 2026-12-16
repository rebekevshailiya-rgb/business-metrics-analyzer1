from datetime import date
from decimal import Decimal
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from sqlalchemy.exc import IntegrityError
from src.database import Base, enable_foreign_keys
from src.models import User, Product, Sale
from src.queries import *

@pytest.fixture
def session():
    engine=create_engine('sqlite:///:memory:',poolclass=StaticPool,connect_args={'check_same_thread':False}); enable_foreign_keys(engine)
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        u=User(username='mgr',email='mgr@example.com',password_hash='!',role='manager'); p=Product(name='Товар',category='A',price=100)
        s.add_all([u,p]); s.flush()
        for d,r,c,n in [(date(2026,1,15),1000,700,5),(date(2026,1,20),600,300,2),(date(2026,2,1),100,70,1)]:
            s.add(Sale(sale_date=d,revenue=r,cost=c,orders_count=n,product_id=p.id,manager_id=u.id))
        s.commit(); yield s
    engine.dispose()

def test_sales_by_month(session): assert [s.sale_date.day for s in get_sales_by_month(session,'2026-01')]==[15,20]
def test_total_revenue(session): assert get_total_revenue(session,'2026-01')==1600
def test_join(session): assert [(u,p) for _,u,p in get_sales_with_manager_and_product(session,'2026-01')]==[('mgr','Товар')]*2
def test_dashboard(session): assert get_kpi_dashboard(session,'2026-01')=={'total_revenue':1600,'total_cost':1000,'total_orders':7,'avg_check':Decimal('228.57'),'profitability':Decimal('37.50')}
def test_group_by(session): assert get_revenue_by_manager(session,'2026-01')==[('mgr',1600)]
def test_empty(session): assert all(v==0 for v in get_kpi_dashboard(session,'2025-01').values())
def test_fk(session):
    session.add(Sale(sale_date=date(2026,1,1),revenue=100,cost=50,orders_count=1,product_id=999,manager_id=1))
    with pytest.raises(IntegrityError): session.flush()
    session.rollback()
def test_orders_constraint(session):
    session.add(Sale(sale_date=date(2026,1,1),revenue=100,cost=50,orders_count=0,product_id=1,manager_id=1))
    with pytest.raises(IntegrityError): session.flush()
    session.rollback()

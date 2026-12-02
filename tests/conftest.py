from datetime import date
from decimal import Decimal
import pytest
from sqlalchemy.orm import Session
from src.database import Base, make_engine
from src.models import Role, Category, User, Product, Sale

@pytest.fixture
def session():
    engine=make_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()

@pytest.fixture
def sample(session):
    role=Role(name='manager');category=Category(name='Книги')
    user=User(username='loginov',email='loginov@example.test',password_hash='TEST_DISABLED',role=role)
    product=Product(name='Учебник',price=Decimal('100.00'),category=category)
    session.add_all([user,product]);session.flush()
    session.add_all([
        Sale(sale_date=date(2026,1,1),revenue=Decimal('1000.00'),cost=Decimal('700.00'),orders_count=5,manager=user,product=product),
        Sale(sale_date=date(2026,1,31),revenue=Decimal('900.00'),cost=Decimal('500.00'),orders_count=3,manager=user,product=product),
        Sale(sale_date=date(2026,2,1),revenue=Decimal('500.00'),cost=Decimal('400.00'),orders_count=2,manager=user,product=product),
    ])
    session.commit()
    return user,product

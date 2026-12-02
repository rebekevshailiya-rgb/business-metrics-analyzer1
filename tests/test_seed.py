from sqlalchemy import select,func
import pytest
from src.database import Base
from src.models import User,Sale,Product,Kpi,Report
from scripts.seed_data import seed_database
from scripts.reset_db import reset_data

def snapshot(session):
    # Сравниваем данные всех восьми таблиц, включая внешние ключи и даты.
    result=[]
    for table in Base.metadata.sorted_tables:
        result.append((table.name,session.execute(select(table).order_by(*table.primary_key.columns)).all()))
    return result

def test_seed_counts(session):
    counts=seed_database(session)
    assert counts['users']==10 and counts['products']==20 and counts['sales']==500
    assert session.scalar(select(func.count(Sale.id)))==500
    assert session.scalar(select(func.count(Kpi.id)))==18
    assert session.scalar(select(func.count(Report.id)))==2

def test_seed_reproducible_after_reset(session):
    seed_database(session);first=snapshot(session)
    session.rollback() # Завершаем транзакцию чтения перед reset.
    reset_data(session)
    seed_database(session);second=snapshot(session)
    assert first==second

def test_repeat_requires_explicit_reset(session):
    seed_database(session)
    with pytest.raises(ValueError,match='уже заполнена'):seed_database(session)

def test_sales_belong_to_managers(session):
    seed_database(session)
    for sale in session.scalars(select(Sale)):
        assert sale.manager.role.name=='manager'
        assert sale.revenue>=sale.cost>=0

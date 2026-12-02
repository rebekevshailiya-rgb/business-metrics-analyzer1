"""Запросы ПЗ № 5. Считаем деньги через Decimal, период задаём как YYYY-MM."""
from datetime import date
from decimal import Decimal
import re
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from src.models import Sale, User, Product

def period_bounds(month):
    if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])', month):
        raise ValueError('Период должен быть в формате YYYY-MM')
    year, number = map(int, month.split('-'))
    return date(year, number, 1), (date(year+1, 1, 1) if number == 12 else date(year, number+1, 1))

def by_period(statement, month):
    start, end = period_bounds(month)
    return statement.where(Sale.sale_date >= start, Sale.sale_date < end)

def get_sales_by_month(session: Session, month: str):
    statement = by_period(select(Sale), month).order_by(Sale.sale_date, Sale.id)
    return list(session.execute(statement).scalars())

def get_total_revenue(session: Session, month: str) -> Decimal:
    value = session.execute(by_period(select(func.sum(Sale.revenue)), month)).scalar_one()
    return value if value is not None else Decimal('0.00')

def get_sales_with_manager_and_product(session: Session, month: str):
    statement = (select(Sale.id, User.username, Product.name, Sale.revenue)
                 .join(User, Sale.manager_id == User.id).join(Product, Sale.product_id == Product.id))
    return session.execute(by_period(statement, month).order_by(Sale.id)).all()

def get_kpi_dashboard(session: Session, month: str):
    statement = select(func.sum(Sale.revenue), func.sum(Sale.cost), func.sum(Sale.orders_count), func.count(Sale.id))
    revenue, cost, orders, count = session.execute(by_period(statement, month)).one()
    revenue = revenue if revenue is not None else Decimal('0.00')
    cost = cost if cost is not None else Decimal('0.00')
    orders = orders or 0
    return {'total_revenue': revenue, 'total_cost': cost, 'total_orders': orders,
            'sales_records': count,
            'avg_check': revenue / orders if orders else None,
            'profitability': (revenue - cost) / revenue * 100 if revenue else None}

def get_revenue_by_manager(session: Session, month: str):
    statement = (select(User.username, func.sum(Sale.revenue).label('revenue'))
                 .join(Sale, Sale.manager_id == User.id).group_by(User.id, User.username))
    return session.execute(by_period(statement, month).order_by(User.username)).all()

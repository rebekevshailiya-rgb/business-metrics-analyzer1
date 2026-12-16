from decimal import Decimal
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from src.models import Sale, User, Product

def get_sales_by_month(session: Session, month: str):
    return list(session.scalars(select(Sale).where(Sale.month == month).order_by(Sale.sale_date, Sale.id)))

def get_total_revenue(session: Session, month: str):
    return session.execute(select(func.sum(Sale.revenue)).where(Sale.month == month)).scalar() or Decimal('0.00')

def get_sales_with_manager_and_product(session: Session, month: str):
    return session.execute(select(Sale, User.username, Product.name).join(User, Sale.manager_id == User.id).join(Product, Sale.product_id == Product.id).where(Sale.month == month).order_by(Sale.id)).all()

def get_kpi_dashboard(session: Session, month: str):
    revenue, cost, orders = session.execute(select(func.sum(Sale.revenue), func.sum(Sale.cost), func.sum(Sale.orders_count)).where(Sale.month == month)).one()
    r, c, n = revenue or Decimal('0'), cost or Decimal('0'), orders or 0
    return {'total_revenue': r, 'total_cost': c, 'total_orders': n, 'avg_check': (r / n).quantize(Decimal('0.01')) if n else Decimal('0.00'), 'profitability': ((r-c)/r*100).quantize(Decimal('0.01')) if r else Decimal('0.00')}

def get_revenue_by_manager(session: Session, month: str):
    return session.execute(select(User.username, func.sum(Sale.revenue).label('revenue')).join(Sale, Sale.manager_id == User.id).where(Sale.month == month).group_by(User.id, User.username).order_by(func.sum(Sale.revenue).desc(), User.id)).all()

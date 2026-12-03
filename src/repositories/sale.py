from decimal import Decimal
from sqlalchemy import select, func
from src.models import Sale
from src.repositories.base import SqlRepository
from src.domain.rules import month_bounds


class SqlSaleRepository(SqlRepository[Sale]):
    model = Sale

    def list_by_month(self, month, limit=1000, offset=0):
        start, end = month_bounds(month)
        return list(self.session.scalars(select(Sale).where(
            Sale.sale_date >= start, Sale.sale_date < end
        ).order_by(Sale.sale_date, Sale.id).limit(limit).offset(offset)))

    def totals(self, month):
        start, end = month_bounds(month)
        revenue, cost, orders = self.session.execute(select(
            func.sum(Sale.revenue), func.sum(Sale.cost), func.sum(Sale.orders_count)
        ).where(Sale.sale_date >= start, Sale.sale_date < end)).one()
        return revenue or Decimal('0'), cost or Decimal('0'), orders or 0

    def has_manager(self, manager_id):
        return self.session.scalar(select(Sale.id).where(Sale.manager_id == manager_id).limit(1)) is not None

    def has_product(self, product_id):
        return self.session.scalar(select(Sale.id).where(Sale.product_id == product_id).limit(1)) is not None

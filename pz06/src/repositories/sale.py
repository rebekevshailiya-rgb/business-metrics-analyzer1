from decimal import Decimal
from sqlalchemy import select,func
from src.models import Sale
from .base import SqlRepository
class SqlSaleRepository(SqlRepository):
    def __init__(self,session): super().__init__(session,Sale)
    def list_by_month(self,month):
        return list(self.session.scalars(select(Sale).where(Sale.month==month).order_by(Sale.sale_date,Sale.id)))
    def list_by_manager(self,id):
        return list(self.session.scalars(select(Sale).where(Sale.manager_id==id)))
    def list_by_product(self,id):
        return list(self.session.scalars(select(Sale).where(Sale.product_id==id)))
    def totals(self,month):
        r,c,n=self.session.execute(select(func.sum(Sale.revenue),func.sum(Sale.cost),func.sum(Sale.orders_count)).where(Sale.month==month)).one()
        return r or Decimal('0.00'),c or Decimal('0.00'),n or 0
    def total_revenue(self,month): return self.totals(month)[0]
    def total_cost(self,month): return self.totals(month)[1]
    def total_orders(self,month): return self.totals(month)[2]

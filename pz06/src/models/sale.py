from datetime import date
from decimal import Decimal
from sqlalchemy import Date, String, Numeric, ForeignKey, CheckConstraint, Computed
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.database import Base

class Sale(Base):
    __tablename__ = 'sales'
    __table_args__ = (CheckConstraint('revenue > 0', name='ck_sale_revenue'), CheckConstraint('cost >= 0', name='ck_sale_cost'), CheckConstraint('orders_count > 0', name='ck_sale_orders'))
    id: Mapped[int] = mapped_column(primary_key=True)
    sale_date: Mapped[date] = mapped_column(Date)
    month: Mapped[str] = mapped_column(String(7), Computed('substr(sale_date, 1, 7)', persisted=True), index=True)
    revenue: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    cost: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    orders_count: Mapped[int] = mapped_column(default=1)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id'), index=True)
    manager_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    product: Mapped['Product'] = relationship(back_populates='sales')
    manager: Mapped['User'] = relationship(back_populates='sales')

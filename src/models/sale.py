from __future__ import annotations
from datetime import date
from decimal import Decimal
from sqlalchemy import Date, Numeric, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.database import Base

class Sale(Base):
    """Одна запись — итоги продаж одного товара у менеджера за дату."""
    __tablename__ = 'sales'
    __table_args__ = (
        CheckConstraint('revenue > 0', name='ck_sales_revenue'),
        CheckConstraint('cost >= 0', name='ck_sales_cost'),
        CheckConstraint('orders_count > 0', name='ck_sales_orders'),
        Index('ix_sales_date', 'sale_date'),
        Index('ix_sales_manager_date', 'manager_id', 'sale_date'),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    sale_date: Mapped[date] = mapped_column(Date)
    revenue: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    cost: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    orders_count: Mapped[int] = mapped_column(default=1)
    manager_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='RESTRICT'))
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id', ondelete='RESTRICT'))
    import_batch_id: Mapped[int | None] = mapped_column(ForeignKey('import_batches.id', ondelete='RESTRICT'), nullable=True)
    manager: Mapped['User'] = relationship(back_populates='sales')
    product: Mapped['Product'] = relationship(back_populates='sales')

    @property
    def month(self):
        # Месяц вычисляем из даты, чтобы не хранить два противоречащих значения.
        return self.sale_date.strftime('%Y-%m')

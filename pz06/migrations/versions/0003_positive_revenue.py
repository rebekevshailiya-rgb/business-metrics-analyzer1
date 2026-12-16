"""Tighten revenue CHECK, retaining generated month and all data."""
from alembic import op
import sqlalchemy as sa
revision='0003'
down_revision='0002'
branch_labels=None
depends_on=None

def change(expr):
    bind=op.get_bind()
    if bind.dialect.name == 'sqlite':
        op.create_table('sales_new',
            sa.Column('id',sa.Integer,primary_key=True),
            sa.Column('sale_date',sa.Date,nullable=False),
            sa.Column('month',sa.String(7),sa.Computed('substr(sale_date, 1, 7)', persisted=True),nullable=False),
            sa.Column('revenue',sa.Numeric(12,2),nullable=False),
            sa.Column('cost',sa.Numeric(12,2),nullable=False),
            sa.Column('orders_count',sa.Integer,nullable=False),
            sa.Column('product_id',sa.Integer,sa.ForeignKey('products.id'),nullable=False),
            sa.Column('manager_id',sa.Integer,sa.ForeignKey('users.id'),nullable=False),
            sa.CheckConstraint(expr,name='ck_sale_revenue'),
            sa.CheckConstraint('cost >= 0',name='ck_sale_cost'),
            sa.CheckConstraint('orders_count > 0',name='ck_sale_orders'))
        cols='id,sale_date,revenue,cost,orders_count,product_id,manager_id'
        op.execute(f'INSERT INTO sales_new ({cols}) SELECT {cols} FROM sales')
        op.drop_table('sales')
        op.rename_table('sales_new','sales')
        for col in ('month','product_id','manager_id'):
            op.create_index(f'ix_sales_{col}','sales',[col])
    else:
        op.drop_constraint('ck_sale_revenue','sales',type_='check')
        op.create_check_constraint('ck_sale_revenue','sales',expr)
def upgrade(): change('revenue > 0')
def downgrade(): change('revenue >= 0')

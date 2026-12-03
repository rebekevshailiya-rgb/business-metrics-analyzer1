"""Strict revenue invariant and idempotent import batches.

Revision: 0003
Revises: 0002
"""
from alembic import op
import sqlalchemy as sa

revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    if connection.scalar(sa.text('SELECT COUNT(*) FROM sales WHERE revenue <= 0')):
        raise RuntimeError('Найдены продажи revenue <= 0. Исправьте их перед миграцией 0003.')
    op.create_table('import_batches',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('period', sa.String(7), nullable=False, unique=True),
        sa.Column('digest', sa.String(64), nullable=False),
        sa.Column('row_count', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()))
    # sales — дочерняя таблица. Batch сохраняет её строки и прежние индексы SQLite.
    with op.batch_alter_table('sales') as batch:
        batch.drop_constraint('ck_sales_revenue', type_='check')
        batch.create_check_constraint('ck_sales_revenue', 'revenue > 0')
        batch.add_column(sa.Column('import_batch_id', sa.Integer(), nullable=True))
        batch.create_foreign_key('fk_sales_import_batch', 'import_batches', ['import_batch_id'], ['id'], ondelete='RESTRICT')


def downgrade():
    with op.batch_alter_table('sales') as batch:
        batch.drop_constraint('fk_sales_import_batch', type_='foreignkey')
        batch.drop_column('import_batch_id')
        batch.drop_constraint('ck_sales_revenue', type_='check')
        batch.create_check_constraint('ck_sales_revenue', 'revenue >= 0')
    op.drop_table('import_batches')

"""add product description
Revision: 0002
Revises: 0001
"""
from alembic import op
import sqlalchemy as sa

revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None
def upgrade():
    op.add_column('products', sa.Column('description', sa.String(length=255), nullable=True))
def downgrade():
    # SQLite >= 3.35 умеет DROP COLUMN без пересоздания таблицы с внешними ключами.
    op.drop_column('products', 'description')

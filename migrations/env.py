from alembic import context
from src.database import Base, DATABASE_URL, make_engine
import src.models

config=context.config
target_metadata=Base.metadata

def run_offline():
    context.configure(url=DATABASE_URL,target_metadata=target_metadata,literal_binds=True,compare_type=True)
    with context.begin_transaction():context.run_migrations()

def run_online():
    engine=make_engine(DATABASE_URL)
    with engine.connect() as connection:
        context.configure(connection=connection,target_metadata=target_metadata,compare_type=True,
                          render_as_batch=connection.dialect.name=='sqlite')
        with context.begin_transaction():context.run_migrations()
    engine.dispose()

if context.is_offline_mode():run_offline()
else:run_online()

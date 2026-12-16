import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv(Path(__file__).resolve().parents[1] / '.env')
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./business_metrics.db')
engine = create_engine(DATABASE_URL, connect_args={'check_same_thread': False} if DATABASE_URL.startswith('sqlite') else {})

def enable_foreign_keys(engine):
    if engine.dialect.name == 'sqlite':
        @event.listens_for(engine, 'connect')
        def _enable(dbapi_connection, _):
            dbapi_connection.execute('PRAGMA foreign_keys=ON')

enable_foreign_keys(engine)
SessionLocal = sessionmaker(bind=engine, autoflush=False)

class Base(DeclarativeBase):
    pass

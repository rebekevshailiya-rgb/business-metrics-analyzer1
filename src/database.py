"""Подключение к БД. Настройки берём из окружения или локального .env."""
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///' + (ROOT / 'business_metrics.db').as_posix())

class Base(DeclarativeBase):
    pass

def make_engine(url, **engine_options):
    parsed = make_url(url)
    options = {'connect_args': {'check_same_thread': False}} if parsed.get_backend_name() == 'sqlite' else {}
    options.update(engine_options)
    engine = create_engine(url, **options)
    if parsed.get_backend_name() == 'sqlite':
        @event.listens_for(engine, 'connect')
        def foreign_keys(connection, record):
            cursor = connection.cursor()
            cursor.execute('PRAGMA foreign_keys=ON')
            cursor.close()
    return engine

engine = make_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

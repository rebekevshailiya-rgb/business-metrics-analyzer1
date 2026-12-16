import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from src.database import Base,enable_foreign_keys
from src.models import User,Product
from src.uow import UnitOfWork
@pytest.fixture
def uow():
    engine=create_engine('sqlite:///:memory:',poolclass=StaticPool,connect_args={'check_same_thread':False})
    enable_foreign_keys(engine); Base.metadata.create_all(engine)
    factory=sessionmaker(bind=engine,autoflush=False)
    with factory.begin() as s:
        s.add_all([User(username='manager',email='m@example.org',password_hash='!',role='manager'),Product(name='Coffee',price=100,category='food')])
    yield UnitOfWork(factory)
    engine.dispose()
@pytest.fixture(autouse=True)
def no_proxy_for_mock_tests(monkeypatch):
    for name in ('HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','http_proxy','https_proxy','all_proxy'):
        monkeypatch.delenv(name,raising=False)

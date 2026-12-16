from sqlalchemy.exc import IntegrityError
from src.database import SessionLocal
from src.models import User
from src.repositories.base import SqlRepository
from src.repositories.sale import SqlSaleRepository
from src.repositories.product import SqlProductRepository
from src.repositories.kpi import SqlKpiRepository
from src.domain.exceptions import ConflictError
class UnitOfWork:
    def __init__(self,session_factory=SessionLocal): self.session_factory=session_factory
    def __enter__(self):
        self.session=self.session_factory()
        self.sales=SqlSaleRepository(self.session)
        self.products=SqlProductRepository(self.session)
        self.kpi=SqlKpiRepository(self.session)
        self.managers=SqlRepository(self.session,User)
        return self
    def __exit__(self,typ,exc,tb):
        try:
            if typ is None: self.commit()
            else: self.rollback()
        except IntegrityError as e:
            self.rollback(); raise ConflictError('Нарушение ограничений БД') from e
        finally: self.session.close()
        if isinstance(exc,IntegrityError): raise ConflictError('Нарушение ограничений БД') from exc
    def commit(self): self.session.commit()
    def rollback(self): self.session.rollback()

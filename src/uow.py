from sqlalchemy.exc import IntegrityError
from src.database import SessionLocal
from src.domain.exceptions import ConflictError
from src.repositories.sale import SqlSaleRepository
from src.repositories.product import SqlProductRepository
from src.repositories.manager import SqlManagerRepository
from src.repositories.kpi import SqlKpiRepository
from src.repositories.import_batch import SqlImportRepository


class UnitOfWork:
    def __init__(self, session_factory=SessionLocal):
        self.session_factory = session_factory
        self.session = None

    def __enter__(self):
        if self.session is not None:
            raise RuntimeError('Не вкладываем одну UoW в другую')
        self.session = self.session_factory()
        self.sales = SqlSaleRepository(self.session)
        self.products = SqlProductRepository(self.session)
        self.managers = SqlManagerRepository(self.session)
        self.kpi = SqlKpiRepository(self.session)
        self.imports = SqlImportRepository(self.session)
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            if exc_type is None:
                self.commit()
            else:
                self.rollback()
                if isinstance(exc, IntegrityError):
                    raise ConflictError('Конфликт данных: проверьте уникальность и связанные записи') from exc
        except IntegrityError as error:
            self.rollback()
            raise ConflictError('Операция нарушает ограничения базы данных') from error
        except Exception:
            self.rollback()
            raise
        finally:
            self.session.close()
            self.session = None

    def flush(self):
        self.session.flush()

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()

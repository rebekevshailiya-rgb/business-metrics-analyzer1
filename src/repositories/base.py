from abc import ABC, abstractmethod
from typing import Generic, TypeVar
from sqlalchemy import select

T = TypeVar('T')


class AbstractRepository(ABC, Generic[T]):
    @abstractmethod
    def add(self, entity: T) -> None: ...

    @abstractmethod
    def get(self, entity_id: int) -> T | None: ...

    @abstractmethod
    def delete(self, entity_id: int) -> None: ...


class SqlRepository(AbstractRepository[T]):
    model = None

    def __init__(self, session):
        self.session = session

    def add(self, entity):
        self.session.add(entity)

    def get(self, entity_id):
        return self.session.get(self.model, entity_id)

    def delete(self, entity_id):
        entity = self.get(entity_id)
        if entity is not None:
            self.session.delete(entity)

    def list(self, limit=100, offset=0):
        return list(self.session.scalars(select(self.model).order_by(self.model.id).limit(limit).offset(offset)))

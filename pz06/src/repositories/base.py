from abc import ABC,abstractmethod
from typing import TypeVar,Generic
from sqlalchemy import select
T=TypeVar('T')
class AbstractRepository(ABC,Generic[T]):
    @abstractmethod
    def add(self,entity:T)->None: ...
    @abstractmethod
    def get(self,entity_id:int)->T|None: ...
    @abstractmethod
    def delete(self,entity_id:int)->None: ...
class SqlRepository(AbstractRepository[T]):
    def __init__(self,session,model): self.session,self.model=session,model
    def add(self,entity): self.session.add(entity); self.session.flush()
    def get(self,entity_id): return self.session.get(self.model,entity_id)
    def delete(self,entity_id):
        entity=self.get(entity_id)
        if entity: self.session.delete(entity); self.session.flush()
    def list(self): return list(self.session.scalars(select(self.model).order_by(self.model.id)))

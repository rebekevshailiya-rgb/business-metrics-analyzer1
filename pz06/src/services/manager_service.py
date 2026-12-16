from src.domain.exceptions import NotFoundError,ConflictError
class ManagerService:
    def __init__(self,uow): self.uow=uow
    def delete(self,id):
        with self.uow:
            manager=self.uow.managers.get(id)
            if not manager or manager.role!='manager': raise NotFoundError('Менеджер не найден')
            if self.uow.sales.list_by_manager(id): raise ConflictError('У менеджера есть заказы (продажи)')
            self.uow.managers.delete(id)

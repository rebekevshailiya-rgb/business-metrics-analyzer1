from src.models import User
from src.schemas.manager import ManagerRead
from src.domain.exceptions import NotFoundError, ConflictError
from src.uow import UnitOfWork


class ManagerService:
    def __init__(self, uow_factory=UnitOfWork):
        self.uow_factory = uow_factory

    def create(self, data):
        with self.uow_factory() as uow:
            user = User(**data.model_dump(), role_id=uow.managers.manager_role(), password_hash='TEST_ACCOUNT_DISABLED')
            uow.managers.add(user)
            uow.flush()
            return ManagerRead.model_validate(user)

    def get(self, manager_id):
        with self.uow_factory() as uow:
            return ManagerRead.model_validate(self._get(uow, manager_id))

    def list(self, limit=100, offset=0):
        with self.uow_factory() as uow:
            return [ManagerRead.model_validate(p) for p in uow.managers.list(limit, offset)]

    def update(self, manager_id, data):
        with self.uow_factory() as uow:
            manager = self._get(uow, manager_id)
            for field, value in data.model_dump(exclude_unset=True).items():
                setattr(manager, field, value)
            uow.flush()
            return ManagerRead.model_validate(manager)

    def delete(self, manager_id):
        with self.uow_factory() as uow:
            self._get(uow, manager_id)
            if uow.sales.has_manager(manager_id):
                raise ConflictError('BR-07: нельзя удалить менеджера с заказами')
            uow.managers.delete(manager_id)

    @staticmethod
    def _get(uow, manager_id):
        manager = uow.managers.get(manager_id)
        if manager is None:
            raise NotFoundError(f'Менеджер {manager_id} не найден')
        return manager

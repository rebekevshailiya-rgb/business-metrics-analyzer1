from sqlalchemy import select
from src.models import User, Role
from src.repositories.base import SqlRepository


class SqlManagerRepository(SqlRepository[User]):
    model = User

    def get(self, entity_id):
        return self.session.scalar(select(User).join(Role).where(User.id == entity_id, Role.name == 'manager'))

    def list(self, limit=100, offset=0):
        return list(self.session.scalars(select(User).join(Role).where(Role.name == 'manager')
                                         .order_by(User.id).limit(limit).offset(offset)))

    def manager_role(self):
        role = self.session.scalar(select(Role).where(Role.name == 'manager'))
        if role is None:
            role = Role(name='manager')
            self.session.add(role)
            self.session.flush()
        return role.id

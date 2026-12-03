from copy import deepcopy
from types import SimpleNamespace


class FakeSaleRepository:
    def __init__(self, items):
        self.items = items

    def add(self, sale):
        sale.id = max(self.items, default=0) + 1
        self.items[sale.id] = sale

    def get(self, sale_id):
        return self.items.get(sale_id)

    def delete(self, sale_id):
        self.items.pop(sale_id, None)

    def list_by_month(self, month, limit=100, offset=0):
        return [sale for sale in self.items.values() if sale.month == month][offset:offset + limit]


class FakeUnitOfWork:
    """Только память Python: ни engine, ни session, ни SQLite."""
    def __init__(self, state):
        self.state = state
        self.sales = FakeSaleRepository(state)
        self.products = SimpleNamespace(get=lambda key: object() if key == 1 else None)
        self.managers = SimpleNamespace(get=lambda key: object() if key == 1 else None)

    def __enter__(self):
        self.before = deepcopy(self.state)
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type:
            self.state.clear()
            self.state.update(self.before)

    def flush(self):
        pass

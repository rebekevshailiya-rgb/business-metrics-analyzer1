from src.models import Product, Category
from src.repositories.base import SqlRepository


class SqlProductRepository(SqlRepository[Product]):
    model = Product

    def category_exists(self, category_id):
        return self.session.get(Category, category_id) is not None

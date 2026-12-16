from .base import SqlRepository
from src.models import Product
class SqlProductRepository(SqlRepository):
    def __init__(self,session): super().__init__(session,Product)

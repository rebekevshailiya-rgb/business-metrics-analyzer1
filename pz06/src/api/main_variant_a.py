# Точка запуска проекта с индивидуальной частью.
from src.api.main import app
from src.api.variant_a import router

app.include_router(router)

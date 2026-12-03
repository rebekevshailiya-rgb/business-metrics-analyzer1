from decimal import Decimal
from fastapi import FastAPI, BackgroundTasks, Query, Request, Response
from fastapi.responses import JSONResponse
from pydantic import Field
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from src.domain.exceptions import DomainError, ValidationError, NotFoundError, ConflictError, ExternalServiceError
from src.domain.rules import validate_month
from src.schemas.common import Schema
from src.schemas.sale import SaleCreate, SaleUpdate, SaleRead, SaleImport
from src.schemas.product import ProductCreate, ProductUpdate, ProductRead
from src.schemas.kpi import KpiCreate, KpiUpdate, KpiRead
from src.schemas.manager import ManagerCreate, ManagerUpdate, ManagerRead
from src.services.sale_service import SaleService
from src.services.product_service import ProductService
from src.services.kpi_service import KpiService
from src.services.manager_service import ManagerService
from src.services.import_service import ImportService
from src.infrastructure.external.rate_client import RateClient, fetch_rates_concurrently, ATTRIBUTION
from src.worker.tasks import TaskStore, recalculate_kpi
from src.uow import UnitOfWork


class RateBatch(Schema):
    pairs: list[tuple[str, str]] = Field(min_length=1, max_length=20)


class RateBatchResult(Schema):
    rates: dict[str, Decimal | None]
    errors: dict[str, str]
    source: str


def create_app(uow_factory=UnitOfWork, rate_client=None):
    app = FastAPI(title='Business Metrics Analyzer — ПЗ № 6', version='0.6.0',
                  description='Вариант Б. Учебный API для локального запуска. Курсы: ' + ATTRIBUTION)
    app.state.uow_factory = uow_factory
    app.state.rate_client = rate_client or RateClient()
    app.state.tasks = TaskStore()
    sales = SaleService(uow_factory)
    products = ProductService(uow_factory)
    managers = ManagerService(uow_factory)
    kpi = KpiService(uow_factory)

    @app.exception_handler(DomainError)
    async def domain_error(request: Request, exc: DomainError):
        codes = {ValidationError: 422, NotFoundError: 404, ConflictError: 409, ExternalServiceError: 502}
        body = {'detail': str(exc)}
        if isinstance(exc, ValidationError):
            body['field'] = exc.field
        return JSONResponse(status_code=codes.get(type(exc), 400), content=body)

    @app.exception_handler(OperationalError)
    async def unavailable(request: Request, exc: OperationalError):
        return JSONResponse(status_code=503, content={'detail': 'База данных недоступна; проверьте миграции и подключение'})

    @app.get('/health')
    def health():
        with uow_factory() as uow:
            uow.session.execute(text('SELECT 1'))
        return {'status': 'ok', 'variant': 'Б'}

    @app.post('/sales/import')
    def import_sales(data: SaleImport):
        return ImportService(uow_factory).import_month(data)

    @app.post('/sales', response_model=SaleRead, status_code=201)
    def create_sale(data: SaleCreate):
        return sales.create(data)

    @app.get('/sales', response_model=list[SaleRead])
    def list_sales(month: str, limit: int = Query(100, ge=1, le=1000), offset: int = Query(0, ge=0)):
        return sales.list_by_month(month, limit, offset)

    @app.get('/sales/{sale_id}', response_model=SaleRead)
    def get_sale(sale_id: int):
        return sales.get(sale_id)

    @app.put('/sales/{sale_id}', response_model=SaleRead)
    def update_sale(sale_id: int, data: SaleUpdate):
        return sales.update(sale_id, data)

    @app.delete('/sales/{sale_id}', status_code=204)
    def delete_sale(sale_id: int):
        sales.delete(sale_id)
        return Response(status_code=204)

    @app.post('/products', response_model=ProductRead, status_code=201)
    def create_product(data: ProductCreate):
        return products.create(data)

    @app.get('/products', response_model=list[ProductRead])
    def list_products(limit: int = Query(100, ge=1, le=1000), offset: int = Query(0, ge=0)):
        return products.list(limit, offset)

    @app.get('/products/{product_id}', response_model=ProductRead)
    def get_product(product_id: int):
        return products.get(product_id)

    @app.put('/products/{product_id}', response_model=ProductRead)
    def update_product(product_id: int, data: ProductUpdate):
        return products.update(product_id, data)

    @app.delete('/products/{product_id}', status_code=204)
    def delete_product(product_id: int):
        products.delete(product_id)
        return Response(status_code=204)

    @app.post('/managers', response_model=ManagerRead, status_code=201)
    def create_manager(data: ManagerCreate):
        return managers.create(data)

    @app.get('/managers', response_model=list[ManagerRead])
    def list_managers(limit: int = Query(100, ge=1, le=1000), offset: int = Query(0, ge=0)):
        return managers.list(limit, offset)

    @app.get('/managers/{manager_id}', response_model=ManagerRead)
    def get_manager(manager_id: int):
        return managers.get(manager_id)

    @app.put('/managers/{manager_id}', response_model=ManagerRead)
    def update_manager(manager_id: int, data: ManagerUpdate):
        return managers.update(manager_id, data)

    @app.delete('/managers/{manager_id}', status_code=204)
    def delete_manager(manager_id: int):
        managers.delete(manager_id)
        return Response(status_code=204)

    @app.post('/kpi', response_model=KpiRead, status_code=201)
    def create_metric(data: KpiCreate):
        return kpi.create(data)

    @app.get('/kpi', response_model=list[KpiRead])
    def list_metrics(month: str):
        return kpi.list_by_month(month)

    @app.post('/kpi/calculate/{month}', response_model=dict[str, Decimal])
    def calculate(month: str):
        return kpi.calculate_for_month(month)

    @app.post('/kpi/recalculate/{month}', status_code=202)
    def recalculate(month: str, background: BackgroundTasks):
        validate_month(month)
        task = app.state.tasks.create(month)
        background.add_task(recalculate_kpi, task['task_id'], month, app.state.tasks, app.state.uow_factory)
        return {'task_id': task['task_id'], 'status': 'PENDING', 'status_url': '/tasks/' + task['task_id']}

    @app.get('/kpi/{metric_id}', response_model=KpiRead)
    def get_metric(metric_id: int):
        return kpi.get(metric_id)

    @app.put('/kpi/{metric_id}', response_model=KpiRead)
    def update_metric(metric_id: int, data: KpiUpdate):
        return kpi.update(metric_id, data)

    @app.delete('/kpi/{metric_id}', status_code=204)
    def delete_metric(metric_id: int):
        kpi.delete(metric_id)
        return Response(status_code=204)

    @app.get('/tasks/{task_id}')
    def task_status(task_id: str):
        return app.state.tasks.get(task_id)

    @app.post('/rates/batch', response_model=RateBatchResult)
    async def rates_batch(data: RateBatch):
        return await fetch_rates_concurrently(data.pairs, rate_client=app.state.rate_client)

    @app.get('/rates/{base}/{target}')
    async def get_rate(base: str, target: str):
        value = await app.state.rate_client.get_rate_async(base, target)
        return {'pair': f'{base}/{target}', 'rate': str(value), 'source': ATTRIBUTION}

    return app


app = create_app()

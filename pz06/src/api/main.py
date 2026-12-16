from fastapi import FastAPI,Request
from fastapi.responses import JSONResponse,Response
from src.domain.exceptions import *
from src.schemas.sale import SaleCreate,SaleUpdate,SaleRead
from src.schemas.product import ProductCreate,ProductRead
from src.schemas.kpi import KpiCreate,KpiRead
from src.services.sale_service import SaleService
from src.services.product_service import ProductService
from src.services.manager_service import ManagerService
from src.services.kpi_service import KpiService
from src.infrastructure.external.rate_client import RateClient,fetch_rates_concurrently
from src.uow import UnitOfWork
app=FastAPI(title='Business Metrics Analyzer',version='0.6')
@app.exception_handler(DomainError)
async def domain_error(request:Request,exc:DomainError):
    codes={NotFoundError:404,ValidationError:422,ConflictError:409,ExternalServiceError:502}
    return JSONResponse(status_code=codes.get(type(exc),400),content={'detail':str(exc),'field':getattr(exc,'field',None)})
@app.post('/sales',status_code=201,response_model=SaleRead)
def create_sale(data:SaleCreate): return SaleService(UnitOfWork()).create(data)
@app.get('/sales',response_model=list[SaleRead])
def list_sales(month:str): return SaleService(UnitOfWork()).list_by_month(month)
@app.get('/sales/{id}',response_model=SaleRead)
def get_sale(id:int): return SaleService(UnitOfWork()).get(id)
@app.put('/sales/{id}',response_model=SaleRead)
def update_sale(id:int,data:SaleUpdate): return SaleService(UnitOfWork()).update(id,data)
@app.delete('/sales/{id}',status_code=204)
def delete_sale(id:int): SaleService(UnitOfWork()).delete(id); return Response(status_code=204)
@app.post('/products',status_code=201,response_model=ProductRead)
def create_product(data:ProductCreate): return ProductService(UnitOfWork()).create(data)
@app.get('/products',response_model=list[ProductRead])
def list_products(): return ProductService(UnitOfWork()).list()
@app.get('/products/{id}',response_model=ProductRead)
def get_product(id:int): return ProductService(UnitOfWork()).get(id)
@app.put('/products/{id}',response_model=ProductRead)
def update_product(id:int,data:ProductCreate): return ProductService(UnitOfWork()).update(id,data)
@app.delete('/products/{id}',status_code=204)
def delete_product(id:int): ProductService(UnitOfWork()).delete(id); return Response(status_code=204)
@app.delete('/managers/{id}',status_code=204)
def delete_manager(id:int): ManagerService(UnitOfWork()).delete(id); return Response(status_code=204)
@app.post('/kpi/calculate/{month}')
def calculate(month:str): return KpiService(UnitOfWork()).calculate_for_month(month)
@app.post('/kpi',status_code=201,response_model=KpiRead)
def create_kpi(data:KpiCreate): return KpiService(UnitOfWork()).create(data)
@app.get('/kpi',response_model=list[KpiRead])
def list_kpi(): return KpiService(UnitOfWork()).list()
@app.get('/kpi/{id}',response_model=KpiRead)
def get_kpi(id:int): return KpiService(UnitOfWork()).get(id)
@app.put('/kpi/{id}',response_model=KpiRead)
def update_kpi(id:int,data:KpiCreate): return KpiService(UnitOfWork()).update(id,data)
@app.delete('/kpi/{id}',status_code=204)
def delete_kpi(id:int): KpiService(UnitOfWork()).delete(id); return Response(status_code=204)
@app.get('/rates/{base}/{target}')
def rate(base:str,target:str): return {'rate':RateClient().get_rate(base.upper(),target.upper())}
@app.get('/rates')
async def rates(): return await fetch_rates_concurrently([('USD','RUB'),('USD','EUR'),('USD','CNY')])

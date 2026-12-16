from datetime import date
from decimal import Decimal
import pytest
from pydantic import ValidationError as SchemaError
from src.domain.exceptions import ValidationError,NotFoundError,ConflictError
from src.schemas.sale import SaleCreate,SaleUpdate
from src.schemas.product import ProductCreate
from src.schemas.kpi import KpiCreate
from src.services.sale_service import SaleService
from src.services.product_service import ProductService
from src.services.manager_service import ManagerService
from src.services.kpi_service import KpiService
from src.models import Sale
def payload(**changes):
    return dict(sale_date='2026-01-15',month='2026-01',revenue='1000.00',cost='600.00',orders_count=5,manager_id=1,product_id=1)|changes
def test_crud_sale(uow):
    s=SaleService(uow); a=s.create(SaleCreate(**payload()))
    assert s.get(a.id)==a and s.list_by_month('2026-01')==[a]
    assert s.update(a.id,SaleUpdate(revenue=1200)).revenue==1200
    s.delete(a.id)
    with pytest.raises(NotFoundError): s.get(a.id)
@pytest.mark.parametrize('bad',[{'revenue':0},{'cost':-1},{'orders_count':0},{'month':'2026-13'},{'month':'2026-02'}])
def test_bad_schema(bad):
    with pytest.raises(SchemaError): SaleCreate(**payload(**bad))
def test_null_update():
    with pytest.raises(SchemaError): SaleUpdate(revenue=None)
@pytest.mark.parametrize('bad',[{'product_id':99},{'manager_id':99}])
def test_missing_fk(uow,bad):
    with pytest.raises(ValidationError): SaleService(uow).create(SaleCreate(**payload(**bad)))
def test_manager_conflict(uow):
    SaleService(uow).create(SaleCreate(**payload()))
    with pytest.raises(ConflictError): ManagerService(uow).delete(1)
def test_uow_rollback(uow):
    with pytest.raises(RuntimeError):
        with uow:
            uow.sales.add(Sale(**SaleCreate(**payload()).model_dump(exclude={'month'})))
            raise RuntimeError('abort')
    with uow: assert not uow.sales.list_by_month('2026-01')
def test_db_strict_revenue(uow):
    with pytest.raises(ConflictError):
        with uow: uow.sales.add(Sale(sale_date=date(2026,1,1),revenue=0,cost=0,orders_count=1,manager_id=1,product_id=1))
def test_kpi(uow):
    SaleService(uow).create(SaleCreate(**payload()))
    s=KpiService(uow)
    assert s.calculate_for_month('2026-01')=={'revenue':1000,'cost':600,'profitability':40,'avg_check':200}
    s.calculate_for_month('2026-01')
    assert len(s.list())==4
    assert all(v==0 for v in s.calculate_for_month('2026-02').values())
def test_product_crud(uow):
    s=ProductService(uow); p=s.create(ProductCreate(name='Tea',category='food',price=80))
    assert s.get(p.id).name=='Tea'
    assert s.update(p.id,ProductCreate(name='Tea2',category='food',price=85)).price==85
    assert len(s.list())==2
    s.delete(p.id)
    with pytest.raises(NotFoundError): s.get(p.id)
def test_kpi_crud(uow):
    s=KpiService(uow); s.calculate_for_month('2026-01')
    p=s.create(KpiCreate(period='2026-02',metric_name='revenue',value=500))
    assert s.get(p.id).value==500
    assert s.update(p.id,KpiCreate(period='2026-02',metric_name='revenue',value=600)).value==600
    s.delete(p.id)
    with pytest.raises(NotFoundError): s.get(p.id)
def test_fake_repository():
    from types import SimpleNamespace
    class Fake:
        def __init__(self): self.items={}
        def add(self,e): e.id=1; e.month=e.sale_date.strftime('%Y-%m'); self.items[1]=e
        def get(self,i): return self.items.get(i)
    class Uow:
        sales=Fake()
        products=SimpleNamespace(get=lambda id: object())
        managers=SimpleNamespace(get=lambda id: SimpleNamespace(role='manager'))
        def __enter__(self): return self
        def __exit__(self,*args): pass
    s=SaleService(Uow()); assert s.create(SaleCreate(**payload())).id==1

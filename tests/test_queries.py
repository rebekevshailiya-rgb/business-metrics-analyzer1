from decimal import Decimal as D
import pytest
from src.queries import (get_sales_by_month,get_total_revenue,get_sales_with_manager_and_product,
                         get_kpi_dashboard,get_revenue_by_manager,period_bounds)

def test_month_filter_and_order(session,sample):
    rows=get_sales_by_month(session,'2026-01')
    assert len(rows)==2
    assert [r.sale_date.day for r in rows]==[1,31]

def test_revenue(session,sample):
    assert get_total_revenue(session,'2026-01')==D('1900.00')

def test_join(session,sample):
    rows=get_sales_with_manager_and_product(session,'2026-01')
    assert len(rows)==2
    assert all(r.username=='loginov' and r.name=='Учебник' for r in rows)

def test_dashboard_weighted_average(session,sample):
    result=get_kpi_dashboard(session,'2026-01')
    assert result['total_revenue']==D('1900.00')
    assert result['total_cost']==D('1200.00')
    assert result['total_orders']==8
    assert result['avg_check']==D('237.50') # 1900/8, а не среднее от 1000/5 и 900/3.
    assert result['profitability']==D('700')/D('1900')*100

def test_grouped_revenue(session,sample):
    assert list(get_revenue_by_manager(session,'2026-01'))==[('loginov',D('1900.00'))]

def test_empty_period(session,sample):
    assert get_sales_by_month(session,'2025-01')==[]
    assert get_total_revenue(session,'2025-01')==0
    result=get_kpi_dashboard(session,'2025-01')
    assert result['total_orders']==0
    assert result['avg_check'] is None and result['profitability'] is None

def test_december_bounds():
    start,end=period_bounds('2026-12')
    assert str(start)=='2026-12-01' and str(end)=='2027-01-01'

@pytest.mark.parametrize('month',['2026-00','2026-13','2026-1','январь','2026-01-01'])
def test_bad_period(month):
    with pytest.raises(ValueError):period_bounds(month)

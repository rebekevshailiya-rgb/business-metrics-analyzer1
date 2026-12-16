from sqlalchemy import select, func, text, inspect
from src.database import engine, SessionLocal, Base
from src.models import *
from src.queries import *

if __name__ == '__main__':
    with engine.connect() as c:
        print('SELECT 1:', c.scalar(text('SELECT 1')))
        print('Foreign keys:', c.scalar(text('PRAGMA foreign_keys')))
        print('Integrity:', c.scalar(text('PRAGMA integrity_check')))
        print('Foreign key violations:', c.execute(text('PRAGMA foreign_key_check')).all())
    print('Tables:', sorted(Base.metadata.tables))
    with SessionLocal() as s:
        for name,t in sorted(Base.metadata.tables.items()): print(name, s.scalar(select(func.count()).select_from(t)))
        m='2026-01'; print('Month:',m)
        print('Sales:',len(get_sales_by_month(s,m)))
        print('Revenue:',get_total_revenue(s,m))
        print('JOIN sample:',[(sale.id,u,p) for sale,u,p in get_sales_with_manager_and_product(s,m)[:3]])
        print('Dashboard:', {k:str(v) for k,v in get_kpi_dashboard(s,m).items()})
        print('By manager:', [(u,str(v)) for u,v in get_revenue_by_manager(s,m)])
        for m in [f'2026-{i:02}' for i in range(1,7)]: print(m, get_total_revenue(s,m))

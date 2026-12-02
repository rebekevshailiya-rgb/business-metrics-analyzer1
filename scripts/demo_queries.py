from pathlib import Path
import sys,json
if __package__ in (None, ''):sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.database import SessionLocal
from src.queries import get_sales_by_month,get_total_revenue,get_sales_with_manager_and_product,get_kpi_dashboard,get_revenue_by_manager

if __name__=='__main__':
    with SessionLocal() as session:
        month='2026-01'
        result={'period':month,'sales_count':len(get_sales_by_month(session,month)),
                'revenue':get_total_revenue(session,month),'dashboard':get_kpi_dashboard(session,month),
                'join_example':[list(r) for r in get_sales_with_manager_and_product(session,month)[:3]],
                'by_manager':[list(r) for r in get_revenue_by_manager(session,month)]}
        print(json.dumps(result,ensure_ascii=False,indent=2,default=str))

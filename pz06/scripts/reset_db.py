import argparse
from sqlalchemy import delete
from src.database import SessionLocal
from src.models import User, Product, Sale, Kpi, MetricSetting, Report

if __name__ == '__main__':
    p=argparse.ArgumentParser(description='Удаление всех записей ТОЛЬКО из тестовой БД'); p.add_argument('--yes',action='store_true'); a=p.parse_args()
    if not a.yes: p.error('Для подтверждения укажите --yes')
    with SessionLocal.begin() as s:
        for model in (Report,Kpi,Sale,MetricSetting,Product,User): s.execute(delete(model))
    print('Тестовые таблицы очищены')

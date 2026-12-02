"""Очищаем записи в учебной БД, сохраняя схему и ревизию Alembic."""
from pathlib import Path
import sys,argparse
if __package__ in (None, ''):sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from sqlalchemy import delete
from src.database import Base,SessionLocal
import src.models

def reset_data(session):
    with session.begin():
        for table in reversed(Base.metadata.sorted_tables):session.execute(delete(table))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Очистка учебной базы')
    parser.add_argument('--yes',action='store_true',help='подтвердить удаление всех тестовых записей')
    args=parser.parse_args()
    if not args.yes:parser.error('Нужен --yes: данные будут удалены, схема останется')
    with SessionLocal() as session:reset_data(session)
    print('Таблицы очищены; миграции сохранены')

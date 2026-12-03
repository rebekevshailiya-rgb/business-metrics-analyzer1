"""Готовим учебную БД один раз; существующие данные не перезаписываем."""
from pathlib import Path
import subprocess
import sys
ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ''):
    sys.path.insert(0, str(ROOT))


def main():
    subprocess.run([sys.executable,'-m','alembic','upgrade','head'],cwd=ROOT,check=True)
    from sqlalchemy import select, func
    from src.database import SessionLocal
    from src.models import User
    from scripts.seed_data import seed_database
    with SessionLocal() as session:
        users = session.scalar(select(func.count(User.id)))
        session.rollback()
        if users:
            print('База уже содержит пользователей. Данные сохранены.')
        else:
            print(seed_database(session))


if __name__ == '__main__':
    main()

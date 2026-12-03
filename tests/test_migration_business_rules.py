import os
from pathlib import Path
import subprocess
import sys
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError

ROOT = Path(__file__).resolve().parents[1]


def migrate(db, *args, expected=0):
    env = dict(os.environ,DATABASE_URL='sqlite:///'+db.as_posix(),PYTHONUTF8='1')
    result = subprocess.run([sys.executable,'-m','alembic',*args],cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8')
    assert result.returncode == expected, result.stdout+result.stderr
    return result


def test_strict_constraint_is_applied_and_reversible(tmp_path):
    db = tmp_path/'rules.db'
    migrate(db,'upgrade','head')
    engine = create_engine('sqlite:///'+db.as_posix())
    with engine.begin() as connection:
        connection.execute(text("INSERT INTO roles(id,name) VALUES(1,'manager')"))
        connection.execute(text("INSERT INTO users(id,username,email,password_hash,role_id) VALUES(1,'test','test@example.test','TEST',1)"))
        connection.execute(text("INSERT INTO categories(id,name) VALUES(1,'books')"))
        connection.execute(text("INSERT INTO products(id,name,price,category_id) VALUES(1,'book',1,1)"))
    insert = text("INSERT INTO sales(sale_date,revenue,cost,orders_count,manager_id,product_id) VALUES('2026-01-01',0,0,1,1,1)")
    with pytest.raises(IntegrityError):
        with engine.begin() as connection: connection.execute(insert)
    migrate(db,'downgrade','0002')
    with engine.begin() as connection: connection.execute(insert)
    result = migrate(db,'upgrade','head',expected=1)
    assert 'revenue <= 0' in result.stderr
    with engine.connect() as connection:
        assert connection.scalar(text('SELECT version_num FROM alembic_version')) == '0002'
    engine.dispose()

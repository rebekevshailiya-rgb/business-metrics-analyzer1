from pathlib import Path
import os,subprocess,sys
from sqlalchemy import inspect,create_engine,text

ROOT=Path(__file__).resolve().parents[1]

def test_upgrade_downgrade_and_metadata(tmp_path):
    db=tmp_path/'migration_test.db'
    env=dict(os.environ,DATABASE_URL='sqlite:///'+db.as_posix(),PYTHONDONTWRITEBYTECODE='1')
    def run(*args):
        result=subprocess.run([sys.executable,'-B','-m','alembic',*args],cwd=ROOT,env=env,capture_output=True,text=True)
        assert result.returncode==0,result.stdout+result.stderr
    run('upgrade','head')
    engine=create_engine('sqlite:///'+db.as_posix())
    with engine.connect() as connection:
        assert connection.scalar(text('SELECT version_num FROM alembic_version'))=='0003'
        assert 'description' in {c['name'] for c in inspect(connection).get_columns('products')}
    seeded=subprocess.run([sys.executable,'-B','scripts/seed_data.py'],cwd=ROOT,env=env,capture_output=True,text=True)
    assert seeded.returncode==0,seeded.stdout+seeded.stderr
    run('downgrade','0001')
    assert 'description' not in {c['name'] for c in inspect(engine).get_columns('products')}
    with engine.connect() as connection:
        assert connection.scalar(text('SELECT COUNT(*) FROM sales'))==500
    run('upgrade','head');run('check')
    run('downgrade','base')
    assert set(inspect(engine).get_table_names()) <= {'alembic_version'}
    run('upgrade','head');engine.dispose()

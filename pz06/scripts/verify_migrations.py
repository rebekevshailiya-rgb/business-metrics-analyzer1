from contextlib import closing
import sys,os,subprocess,tempfile,sqlite3
with tempfile.TemporaryDirectory() as d:
 p=d+'/test.db'; env=dict(os.environ,DATABASE_URL='sqlite:///'+p)
 def cmd(*args): subprocess.run([sys.executable,'-m','alembic',*args],env=env,check=True)
 def cols():
  with closing(sqlite3.connect(p)) as c: return [r[1] for r in c.execute('pragma table_info(products)')]
 cmd('upgrade','0001'); assert 'description' not in cols(); print('0001: 6 таблиц, description отсутствует')
 with closing(sqlite3.connect(p)) as c: assert len(c.execute("select name from sqlite_master where type='table' and name != 'alembic_version'").fetchall())==6
 cmd('upgrade','head'); assert 'description' in cols(); print('0002: description добавлено')
 cmd('downgrade','0001'); assert 'description' not in cols(); print('downgrade 0001: description удалено')
 cmd('upgrade','head'); assert 'description' in cols(); print('upgrade head: description восстановлено')
 cmd('check'); cmd('downgrade','base')
 with closing(sqlite3.connect(p)) as c: assert c.execute("select name from sqlite_master where type='table' and name != 'alembic_version'").fetchall()==[]
 print('downgrade base: все 6 таблиц удалены')

"""Проверка настоящего Uvicorn по HTTP на отдельной временной базе."""
from pathlib import Path
import os
import json
import socket
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
import httpx

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs/services'


def run():
    DOCS.mkdir(parents=True, exist_ok=True)
    checks = []
    with tempfile.TemporaryDirectory(prefix='bma-pz06-') as temp:
        env = dict(os.environ, DATABASE_URL='sqlite:///' + (Path(temp)/'runtime.db').as_posix(), PYTHONUTF8='1')
        for args in [('alembic','upgrade','head')]:
            result = subprocess.run([sys.executable,'-m',*args],cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8')
            if result.returncode: raise RuntimeError(result.stdout+result.stderr)
        seeded = subprocess.run([sys.executable,'scripts/seed_data.py'],cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8')
        if seeded.returncode: raise RuntimeError(seeded.stdout+seeded.stderr)
        with socket.socket() as listener:
            listener.bind(('127.0.0.1',0))
            port = listener.getsockname()[1]
        with (DOCS/'uvicorn_run.log').open('w',encoding='utf-8') as log:
            process = subprocess.Popen([sys.executable,'-m','uvicorn','src.api.main:app','--host','127.0.0.1','--port',str(port)],
                cwd=ROOT,env=env,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:
                with httpx.Client(base_url=f'http://127.0.0.1:{port}',timeout=5,trust_env=False) as client:
                    deadline = time.monotonic()+15
                    while True:
                        try:
                            if client.get('/health').status_code == 200: break
                        except httpx.TransportError: pass
                        if time.monotonic() > deadline: raise RuntimeError('Uvicorn не запустился')
                        time.sleep(0.05)

                    def check(method,url,status,body=None):
                        response = client.request(method,url,json=body) if body is not None else client.request(method,url)
                        assert response.status_code == status,(method,url,response.status_code,response.text)
                        checks.append({'method':method,'path':url,'status':response.status_code})
                        return response.json() if response.content else None

                    check('GET','/health',200)
                    sale_body = dict(sale_date='2026-01-10',month='2026-01',revenue='1500',cost='1000',orders_count=5,manager_id=1,product_id=1)
                    sale = check('POST','/sales',201,sale_body)
                    check('GET',f"/sales/{sale['id']}",200)
                    check('PUT',f"/sales/{sale['id']}",200,{'revenue':'1600'})
                    check('POST','/sales',422,dict(sale_body,revenue='0'))
                    check('DELETE','/managers/1',409)
                    check('DELETE',f"/sales/{sale['id']}",204)
                    check('GET',f"/sales/{sale['id']}",404)
                    product = check('POST','/products',201,dict(name='Товар для HTTP-проверки',price='120',category_id=1))
                    check('PUT',f"/products/{product['id']}",200,{'price':'130'})
                    check('DELETE',f"/products/{product['id']}",204)
                    manager = check('POST','/managers',201,dict(username='http_demo',email='http_demo@example.test'))
                    check('PUT',f"/managers/{manager['id']}",200,{'username':'http_demo_updated'})
                    check('DELETE',f"/managers/{manager['id']}",204)
                    metric = check('POST','/kpi',201,dict(period='2027-01',metric_name='revenue',value='10'))
                    check('PUT',f"/kpi/{metric['id']}",200,{'value':'11'})
                    check('DELETE',f"/kpi/{metric['id']}",204)
                    calculated = check('POST','/kpi/calculate/2026-01',200)
                    repeated = check('POST','/kpi/calculate/2026-01',200)
                    assert calculated == repeated
                    job = check('POST','/kpi/recalculate/2026-01',202)
                    for _ in range(100):
                        task = check('GET',job['status_url'],200)
                        if task['status'] in ('SUCCESS','FAILURE'): break
                        time.sleep(0.02)
                    assert task['status'] == 'SUCCESS',task
                    imported_body = dict(sale_body,sale_date='2027-02-01',month='2027-02')
                    imported = check('POST','/sales/import',200,{'month':'2027-02','sales':[imported_body]})
                    replay = check('POST','/sales/import',200,{'month':'2027-02','sales':[imported_body]})
                    assert not imported['replayed'] and replay['replayed']
                    (DOCS/'openapi.json').write_text(json.dumps(client.get('/openapi.json').json(),ensure_ascii=False,indent=2),encoding='utf-8')
                    result = dict(tested_at=datetime.now(timezone.utc).isoformat(),transport='Real Uvicorn HTTP on 127.0.0.1',
                        variant='Б',seed=json.loads(seeded.stdout),checks=checks,kpi=calculated,task=task,import_replay=replay)
            finally:
                if os.name == 'nt':
                    # Windows venv может иметь дочерний python: завершаем только наше дерево процессов.
                    subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True)
                    process.wait(timeout=10)
                else:
                    process.terminate()
                    try: process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill();process.wait()
    (DOCS/'api_demo_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'http_checks':len(checks),'task_status':task['status'],'kpi':calculated},ensure_ascii=False,indent=2))


if __name__ == '__main__':
    run()

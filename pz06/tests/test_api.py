from unittest.mock import patch
from fastapi.testclient import TestClient
from src.api.main import app
from test_services import payload

def test_api(uow):
    with patch('src.api.main.UnitOfWork',return_value=uow):
        c=TestClient(app)
        r=c.post('/sales',json=payload()); assert r.status_code==201
        i=r.json()['id']
        assert c.get('/sales',params={'month':'2026-01'}).status_code==200
        assert c.get(f'/sales/{i}').status_code==200
        assert c.put(f'/sales/{i}',json={'cost':500}).status_code==200
        assert c.post('/sales',json=payload(revenue=0)).status_code==422
        assert c.delete('/managers/1').status_code==409
        assert c.delete(f'/sales/{i}').status_code==204
        assert c.get(f'/sales/{i}').status_code==404

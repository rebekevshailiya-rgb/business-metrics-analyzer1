import httpx
import respx
from src.infrastructure.external.rate_client import BASE_URL, RateClient


def test_api_crud_sales_and_http_errors(api, sale_data, business):
    body = sale_data.model_dump(mode='json')
    created = api.post('/sales',json=body)
    assert created.status_code == 201
    sale_id = created.json()['id']
    assert api.get(f'/sales/{sale_id}').status_code == 200
    assert len(api.get('/sales',params={'month':'2026-01'}).json()) == 1
    assert api.put(f'/sales/{sale_id}',json={'revenue':'1600'}).status_code == 200
    assert api.put(f'/sales/{sale_id}',json={'revenue':'1'}).status_code == 422
    assert api.put(f'/sales/{sale_id}',json={'cost':None}).status_code == 422
    assert api.get('/sales',params={'month':'wrong'}).status_code == 422
    assert api.post('/sales',json=dict(body,revenue='0')).status_code == 422
    assert api.post('/sales',json=dict(body,product_id=999)).status_code == 422
    assert api.delete('/managers/'+str(business[2]['manager_id'])).status_code == 409
    assert api.delete(f'/sales/{sale_id}').status_code == 204
    assert api.get(f'/sales/{sale_id}').status_code == 404
    assert api.get('/health').json()['variant'] == 'Б'


def test_api_product_manager_and_kpi_crud(api,business):
    product = api.post('/products',json={'name':'Кофе','price':'300','category_id':business[2]['category_id']})
    assert product.status_code == 201
    product_id = product.json()['id']
    assert api.get(f'/products/{product_id}').json()['name'] == 'Кофе'
    assert api.put(f'/products/{product_id}',json={'price':'350'}).status_code == 200
    assert api.get('/products').status_code == 200
    assert api.delete(f'/products/{product_id}').status_code == 204
    assert api.get(f'/products/{product_id}').status_code == 404
    manager = api.post('/managers',json={'username':'second','email':'second@example.test'})
    assert manager.status_code == 201
    manager_id = manager.json()['id']
    assert api.get(f'/managers/{manager_id}').status_code == 200
    assert api.put(f'/managers/{manager_id}',json={'username':'third'}).status_code == 200
    assert api.get('/managers').status_code == 200
    assert api.delete(f'/managers/{manager_id}').status_code == 204
    assert api.get(f'/managers/{manager_id}').status_code == 404
    metric = api.post('/kpi',json={'period':'2026-01','metric_name':'revenue','value':'10'})
    assert metric.status_code == 201
    metric_id = metric.json()['id']
    assert api.post('/kpi',json={'period':'2026-01','metric_name':'revenue','value':'10'}).status_code == 409
    assert api.get(f'/kpi/{metric_id}').status_code == 200
    assert api.put(f'/kpi/{metric_id}',json={'value':'20'}).status_code == 200
    assert api.get('/kpi',params={'month':'2026-01'}).status_code == 200
    assert api.delete(f'/kpi/{metric_id}').status_code == 204
    assert api.get(f'/kpi/{metric_id}').status_code == 404


def test_api_import_calculate_and_background_status(api,sale_data):
    payload = {'month':'2026-01','sales':[sale_data.model_dump(mode='json')]}
    assert api.post('/sales/import',json=payload).json()['replayed'] is False
    assert api.post('/sales/import',json=payload).json()['replayed'] is True
    metrics = api.post('/kpi/calculate/2026-01')
    assert metrics.status_code == 200 and metrics.json()['avg_check'] == '300.00'
    task = api.post('/kpi/recalculate/2026-01')
    assert task.status_code == 202
    status = api.get(task.json()['status_url']).json()
    assert status['status'] == 'SUCCESS' and status['result']['revenue'] == '1500.00'
    assert api.get('/tasks/missing').status_code == 404
    assert api.post('/kpi/recalculate/wrong').status_code == 422


@respx.mock
def test_api_external_rates_and_partial_results(api):
    api.app.state.rate_client = RateClient(retry_delay=0, cache_ttl=0)
    good = respx.get(f'{BASE_URL}/USD').mock(return_value=httpx.Response(200,json={
        'result':'success','base_code':'USD','rates':{'RUB':92.5}}))
    respx.get(f'{BASE_URL}/BAD').mock(return_value=httpx.Response(404))
    response = api.get('/rates/USD/RUB')
    assert response.status_code == 200 and response.json()['rate'] == '92.5'
    assert api.get('/rates/BAD/RUB').status_code == 502
    assert api.get('/rates/usd/RUB').status_code == 422
    batch = api.post('/rates/batch',json={'pairs':[['USD','RUB'],['BAD','EUR']]}).json()
    assert batch['rates']['USD/RUB'] == '92.5'
    assert batch['rates']['BAD/EUR'] is None and batch['errors']

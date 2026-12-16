from decimal import Decimal
import httpx,respx,pytest
from src.infrastructure.external.rate_client import RateClient,fetch_rates_concurrently,BASE_URL
from src.domain.exceptions import ExternalServiceError
@respx.mock
def test_rate_success():
    respx.get(BASE_URL+'/USD').respond(json={'rates':{'RUB':92.5}})
    assert RateClient().get_rate('USD','RUB')==Decimal('92.5')
@respx.mock
def test_retry_failure():
    r=respx.get(BASE_URL+'/USD').mock(side_effect=httpx.ConnectError('network'))
    with pytest.raises(ExternalServiceError): RateClient().get_rate('USD','RUB')
    assert r.call_count==3
@respx.mock
def test_no_retry_404():
    r=respx.get(BASE_URL+'/USD').respond(404)
    with pytest.raises(ExternalServiceError): RateClient().get_rate('USD','RUB')
    assert r.call_count==1
@pytest.mark.asyncio
@respx.mock
async def test_async():
    respx.get(BASE_URL+'/USD').respond(json={'rates':{'RUB':92.5,'EUR':.92}})
    respx.get(BASE_URL+'/XXX').respond(500)
    assert await fetch_rates_concurrently([('USD','RUB'),('USD','EUR'),('XXX','EUR')])=={'USD/RUB':Decimal('92.5'),'USD/EUR':Decimal('.92'),'XXX/EUR':Decimal('0.00')}

from decimal import Decimal
import httpx
import pytest
import respx
from src.infrastructure.external.rate_client import RateClient, BASE_URL
from src.domain.exceptions import ExternalServiceError, ValidationError


def payload(rates=None):
    return {'result':'success', 'base_code':'USD', 'rates':rates or {'RUB':92.5, 'EUR':0.92}}


@respx.mock
def test_rate_success_cache_and_same_currency():
    route = respx.get(f'{BASE_URL}/USD').mock(return_value=httpx.Response(200, json=payload()))
    client = RateClient(retry_delay=0)
    assert client.get_rate('USD','RUB') == Decimal('92.5')
    assert client.get_rate('USD','RUB') == Decimal('92.5')
    assert client.get_rate('USD','USD') == 1
    assert route.call_count == 1


@respx.mock
def test_rate_transport_retry_then_success():
    route = respx.get(f'{BASE_URL}/USD').mock(side_effect=[httpx.ConnectError('network'),
        httpx.Response(503), httpx.Response(200, json=payload())])
    assert RateClient(retry_delay=0).get_rate('USD','RUB') == Decimal('92.5')
    assert route.call_count == 3


@respx.mock
def test_rate_retry_exhausted():
    route = respx.get(f'{BASE_URL}/USD').mock(side_effect=httpx.ReadTimeout('timeout'))
    with pytest.raises(ExternalServiceError):
        RateClient(retry_delay=0).get_rate('USD','RUB')
    assert route.call_count == 3


@pytest.mark.parametrize('status',[400,404,429])
@respx.mock
def test_client_errors_are_not_retried(status):
    route = respx.get(f'{BASE_URL}/USD').mock(return_value=httpx.Response(status))
    with pytest.raises(ExternalServiceError):
        RateClient(retry_delay=0).get_rate('USD','RUB')
    assert route.call_count == 1


@pytest.mark.parametrize('body', [[], {}, {'result':'error'},
    {'result':'success','base_code':'EUR','rates':{'RUB':92}},
    {'result':'success','base_code':'USD','rates':{}},
    payload({'RUB':0}), payload({'RUB':'NaN'}), payload({'RUB':-1})])
@respx.mock
def test_invalid_external_payload(body):
    route = respx.get(f'{BASE_URL}/USD').mock(return_value=httpx.Response(200,json=body))
    with pytest.raises(ExternalServiceError):
        RateClient(retry_delay=0).get_rate('USD','RUB')
    assert route.call_count == 1


@respx.mock
def test_invalid_json():
    respx.get(f'{BASE_URL}/USD').mock(return_value=httpx.Response(200,text='not json'))
    with pytest.raises(ExternalServiceError):
        RateClient(retry_delay=0).get_rate('USD','RUB')


def test_currency_validation():
    with pytest.raises(ValidationError):
        RateClient().get_rate('../USD','rub')

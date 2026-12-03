import asyncio
from decimal import Decimal
import httpx
import pytest
import respx
from src.infrastructure.external.rate_client import RateClient, BASE_URL, fetch_rates_concurrently
from src.domain.exceptions import ValidationError


@respx.mock
async def test_async_retry_and_batch_partial_failure():
    usd = respx.get(f'{BASE_URL}/USD').mock(side_effect=[httpx.ConnectError('network'),
        httpx.Response(200,json={'result':'success','base_code':'USD','rates':{'RUB':92.5}})])
    bad = respx.get(f'{BASE_URL}/BAD').mock(return_value=httpx.Response(404))
    result = await fetch_rates_concurrently([('USD','RUB'),('BAD','EUR')],rate_client=RateClient(retry_delay=0))
    assert result['rates']['USD/RUB'] == Decimal('92.5')
    assert result['rates']['BAD/EUR'] is None and 'BAD/EUR' in result['errors']
    assert usd.call_count == 2 and bad.call_count == 1


async def test_batch_really_overlaps_io():
    active = peak = 0

    async def handler(request):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.02)
        active -= 1
        base = request.url.path.split('/')[-1]
        return httpx.Response(200,json={'result':'success','base_code':base,'rates':{'RUB':90}})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        result = await fetch_rates_concurrently([('USD','RUB'),('EUR','RUB'),('CNY','RUB')],client,concurrency=2)
    assert peak == 2 and result['errors'] == {}


@respx.mock
async def test_async_failure_after_three_attempts():
    route = respx.get(f'{BASE_URL}/USD').mock(return_value=httpx.Response(503))
    result = await fetch_rates_concurrently([('USD','RUB')],rate_client=RateClient(retry_delay=0))
    assert result['rates']['USD/RUB'] is None and route.call_count == 3


async def test_batch_limits():
    with pytest.raises(ValidationError):
        await fetch_rates_concurrently([('USD','RUB')]*21)
    with pytest.raises(ValidationError):
        await fetch_rates_concurrently([],concurrency=0)

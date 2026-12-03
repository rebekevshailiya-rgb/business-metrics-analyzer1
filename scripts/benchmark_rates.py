"""Сравнение 5 последовательных и 5 конкурентных HTTP I/O с задержкой 0,5 с в моке."""
from pathlib import Path
import sys
if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import asyncio
import json
from time import perf_counter
import httpx
from src.infrastructure.external.rate_client import RateClient, fetch_rates_concurrently

PAIRS = [('USD','RUB'),('EUR','RUB'),('CNY','RUB'),('GBP','RUB'),('JPY','RUB')]


async def benchmark():
    async def delayed(request):
        await asyncio.sleep(0.5)
        base = request.url.path.split('/')[-1]
        return httpx.Response(200,json={'result':'success','base_code':base,'rates':{'RUB':90}})

    async with httpx.AsyncClient(transport=httpx.MockTransport(delayed)) as client:
        sequential_client = RateClient(cache_ttl=0)
        start = perf_counter()
        sequential = [await sequential_client.get_rate_async(*pair,client) for pair in PAIRS]
        sequential_seconds = perf_counter() - start
        start = perf_counter()
        concurrent = await fetch_rates_concurrently(PAIRS,client,RateClient(cache_ttl=0))
        concurrent_seconds = perf_counter() - start
    assert not concurrent['errors']
    assert list(concurrent['rates'].values()) == sequential
    return {'requests':5, 'mock_delay_seconds':0.5, 'sequential_seconds':sequential_seconds,
            'concurrent_seconds':concurrent_seconds, 'speedup':sequential_seconds/concurrent_seconds,
            'method':'Один AsyncClient, кэш отключён. Сравнивается последовательное и конкурентное ожидание I/O; это не замер внешнего API.'}


if __name__ == '__main__':
    result = asyncio.run(benchmark())
    destination = Path(__file__).resolve().parents[1] / 'docs/services/benchmark_results.json'
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))

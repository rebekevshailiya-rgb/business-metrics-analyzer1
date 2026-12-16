import asyncio
from decimal import Decimal,InvalidOperation
import httpx
from tenacity import retry,stop_after_attempt,wait_exponential,retry_if_exception_type
from src.domain.exceptions import ExternalServiceError
BASE_URL='https://open.er-api.com/v6/latest'
class TemporaryRateError(Exception): pass
def parse_rate(response,target):
    if response.status_code in (408,429) or response.status_code>=500: raise TemporaryRateError(str(response.status_code))
    response.raise_for_status()
    rate=Decimal(str(response.json()['rates'][target]))
    if not rate.is_finite() or rate<=0: raise ValueError('invalid rate')
    return rate
class RateClient:
    def __init__(self,timeout=5): self.timeout=timeout
    @retry(stop=stop_after_attempt(3),wait=wait_exponential(multiplier=.5,max=4),retry=retry_if_exception_type((httpx.TransportError,TemporaryRateError)),reraise=True)
    def _get(self,base,target):
        return parse_rate(httpx.get(f'{BASE_URL}/{base}',timeout=self.timeout),target)
    def get_rate(self,base,target):
        try: return self._get(base,target)
        except (httpx.HTTPError,TemporaryRateError,KeyError,ValueError,TypeError,InvalidOperation) as e:
            raise ExternalServiceError('Ошибка получения курса') from e
async def fetch_rate(client,base,target):
    return parse_rate(await client.get(f'{BASE_URL}/{base}'),target)
async def fetch_rates_concurrently(pairs):
    async with httpx.AsyncClient(timeout=5) as client:
        # Ошибка одной пары не отменяет успешные результаты других запросов.
        results=await asyncio.gather(*(fetch_rate(client,b,t) for b,t in pairs),return_exceptions=True)
    return {f'{b}/{t}': Decimal('0.00') if isinstance(r,Exception) else r for (b,t),r in zip(pairs,results)}

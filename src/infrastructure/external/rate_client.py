import asyncio
from decimal import Decimal, InvalidOperation
import re
from threading import Lock
from time import monotonic
import httpx
from tenacity import Retrying, AsyncRetrying, retry_if_exception_type, stop_after_attempt, wait_exponential
from src.domain.exceptions import ExternalServiceError, ValidationError

BASE_URL = 'https://open.er-api.com/v6/latest'
ATTRIBUTION = 'Rates By Exchange Rate API — https://www.exchangerate-api.com'


class _TemporaryHTTPError(Exception):
    pass


class RateClient:
    def __init__(self, timeout=5.0, retry_delay=0.25, attempts=3, cache_ttl=3600):
        self.timeout = timeout
        self.retry_delay = retry_delay
        self.attempts = attempts
        self.cache_ttl = cache_ttl
        self._cache = {}
        self._lock = Lock()

    @staticmethod
    def _pair(base, target):
        if not all(isinstance(c, str) and re.fullmatch(r'[A-Z]{3}', c) for c in (base, target)):
            raise ValidationError('Код валюты: три заглавные латинские буквы', 'currency')

    def _cached(self, base, target):
        self._pair(base, target)
        if base == target:
            return Decimal('1')
        with self._lock:
            entry = self._cache.get((base, target))
            if entry and monotonic() < entry[0]:
                return entry[1]
        return None

    def _remember(self, base, target, data):
        try:
            if data.get('result') != 'success' or data.get('base_code') != base:
                raise ValueError('Внешний сервис вернул ошибку или другую базовую валюту')
            value = Decimal(str(data['rates'][target]))
            if not value.is_finite() or value <= 0:
                raise ValueError('Курс должен быть положительным конечным числом')
        except (KeyError, TypeError, AttributeError, ValueError, InvalidOperation) as exc:
            raise ExternalServiceError('Некорректный ответ сервиса курсов валют') from exc
        with self._lock:
            # Ограничиваем память при произвольных парах на учебном API.
            if len(self._cache) >= 1000:
                self._cache.clear()
            self._cache[(base, target)] = (monotonic() + self.cache_ttl, value)
        return value

    @staticmethod
    def _response(response):
        if response.status_code in (500, 502, 503, 504):
            raise _TemporaryHTTPError('Внешний сервис временно недоступен')
        response.raise_for_status()
        return response.json()

    def _retry(self):
        return dict(stop=stop_after_attempt(self.attempts),
                    wait=wait_exponential(multiplier=self.retry_delay, max=4),
                    retry=retry_if_exception_type((httpx.TransportError, _TemporaryHTTPError)), reraise=True)

    def get_rate(self, base, target, client=None):
        cached = self._cached(base, target)
        if cached is not None:
            return cached
        if client is None:
            with httpx.Client(timeout=self.timeout) as owned:
                return self.get_rate(base, target, owned)
        try:
            # Преобразуем ошибку в доменную только ПОСЛЕ retry, иначе он не сработает.
            for attempt in Retrying(**self._retry()):
                with attempt:
                    data = self._response(client.get(f'{BASE_URL}/{base}', timeout=self.timeout))
            return self._remember(base, target, data)
        except (httpx.HTTPError, _TemporaryHTTPError, ValueError) as exc:
            raise ExternalServiceError('Не удалось получить курс валют') from exc

    async def get_rate_async(self, base, target, client=None):
        cached = self._cached(base, target)
        if cached is not None:
            return cached
        if client is None:
            async with httpx.AsyncClient(timeout=self.timeout) as owned:
                return await self.get_rate_async(base, target, owned)
        try:
            async for attempt in AsyncRetrying(**self._retry()):
                with attempt:
                    response = await client.get(f'{BASE_URL}/{base}', timeout=self.timeout)
                    data = self._response(response)
            return self._remember(base, target, data)
        except (httpx.HTTPError, _TemporaryHTTPError, ValueError) as exc:
            raise ExternalServiceError('Не удалось получить курс валют') from exc


async def fetch_rates_concurrently(pairs, client=None, rate_client=None, concurrency=5):
    if not 1 <= concurrency <= 20:
        raise ValidationError('Параллелизм должен быть от 1 до 20', 'concurrency')
    if len(pairs) > 20:
        raise ValidationError('За один вызов допускается не более 20 пар', 'pairs')
    rate_client = rate_client or RateClient()
    if client is None:
        async with httpx.AsyncClient(timeout=rate_client.timeout) as owned:
            return await fetch_rates_concurrently(pairs, owned, rate_client, concurrency)
    semaphore = asyncio.Semaphore(concurrency)

    async def fetch(pair):
        async with semaphore:
            return await rate_client.get_rate_async(*pair, client=client)

    # Одна ошибка не уничтожает удачные ответы. Ошибку показываем явно, не как нулевой курс.
    results = await asyncio.gather(*(fetch(pair) for pair in pairs), return_exceptions=True)
    rates, errors = {}, {}
    for pair, result in zip(pairs, results):
        name = '/'.join(pair)
        if isinstance(result, Exception):
            rates[name] = None
            errors[name] = str(result)
        else:
            rates[name] = result
    return {'rates': rates, 'errors': errors, 'source': ATTRIBUTION}

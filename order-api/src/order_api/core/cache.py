"""Cache Redis — cache-aside pattern com decorator."""

import functools
import json
import logging

from redis.asyncio import Redis

logger = logging.getLogger("order_api")


async def get_cached(redis: Redis, key: str) -> str | None:
    """Lê valor do cache."""
    return await redis.get(key)


async def set_cached(redis: Redis, key: str, value: str, ttl: int = 300) -> None:
    """Grava valor no cache com TTL."""
    await redis.setex(key, ttl, value)


async def invalidate(redis: Redis, key: str) -> None:
    """Remove uma chave do cache."""
    await redis.delete(key)


async def invalidate_pattern(redis: Redis, pattern: str) -> None:
    """Remove todas as chaves que correspondem ao pattern."""
    async for key in redis.scan_iter(match=pattern):
        await redis.delete(key)


def cached(ttl: int = 300, prefix: str = ""):
    """Decorator que implementa cache-aside pattern.

    O primeiro argumento posicional do método decorado deve ser `self`,
    e a instância deve ter um atributo `_redis: Redis`.
    """

    def decorator(func):
        @functools.wraps(func)
        async def wrapper(self, *args, **kwargs):
            redis: Redis = self._redis
            cache_key = f"{prefix or func.__qualname__}:{args}:{kwargs}"

            # Tenta ler do cache
            cached_value = await redis.get(cache_key)
            if cached_value is not None:
                logger.debug("Cache HIT: %s", cache_key)
                return json.loads(cached_value)

            logger.debug("Cache MISS: %s", cache_key)

            # Cache miss → executa a função original
            result = await func(self, *args, **kwargs)

            # Popula o cache
            if result is not None:
                await redis.setex(cache_key, ttl, json.dumps(result, default=str))

            return result

        return wrapper

    return decorator

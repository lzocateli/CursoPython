"""
Módulo 11 — Cache com Redis (Padrão Cache-Aside)
==================================================
Demonstra conexão async com Redis, funções de cache (get/set/invalidate),
decorator @cached para métodos de serviço, e exemplo de uso com
ProductService incluindo invalidação ao atualizar dados.
"""

import functools
import json
from typing import Any, Callable, Optional

import redis.asyncio as redis

# --- Pool de conexão async (reutilizado por toda a aplicação) ---
_redis_pool: Optional[redis.Redis] = None


async def get_redis(url: str = "redis://localhost:6379/0") -> redis.Redis:
    """Retorna (ou cria) o pool de conexão Redis."""
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = redis.from_url(url, decode_responses=True)
    return _redis_pool


# ============================
# Funções básicas de cache
# ============================


async def get_cached(key: str) -> Optional[Any]:
    """Busca valor no cache. Retorna None se não existir."""
    r = await get_redis()
    data = await r.get(key)
    return json.loads(data) if data else None


async def set_cached(key: str, value: Any, ttl_seconds: int = 300) -> None:
    """Grava valor no cache com TTL (padrão: 5 minutos)."""
    r = await get_redis()
    await r.set(key, json.dumps(value, default=str), ex=ttl_seconds)


async def invalidate(pattern: str) -> int:
    """Remove todas as chaves que correspondem ao padrão (ex: 'product:*')."""
    r = await get_redis()
    keys = [k async for k in r.scan_iter(match=pattern)]
    if keys:
        return await r.delete(*keys)
    return 0


# ============================
# Decorator @cached
# ============================


def cached(prefix: str, ttl: int = 300) -> Callable:
    """
    Decorator para métodos async de serviço.
    Gera a chave no formato: prefix:arg1:arg2:...
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            # args[0] é self; os demais formam a chave
            cache_key = f"{prefix}:{':'.join(str(a) for a in args[1:])}"

            # Tenta buscar do cache primeiro (cache-aside)
            result = await get_cached(cache_key)
            if result is not None:
                return result

            # Cache miss — busca a fonte real
            result = await func(*args, **kwargs)

            if result is not None:
                await set_cached(cache_key, result, ttl_seconds=ttl)
            return result

        return wrapper

    return decorator


# ============================
# Exemplo: ProductService
# ============================


class ProductService:
    """Serviço de produtos com cache-aside e invalidação."""

    def __init__(self, repository: Any) -> None:
        self._repo = repository

    @cached(prefix="product", ttl=600)
    async def get_by_id(self, product_id: int) -> Optional[dict]:
        """Busca produto por ID — resultado cacheado por 10 min."""
        entity = await self._repo.get(product_id)
        if entity is None:
            return None
        return {"id": entity.id, "name": entity.name, "price": str(entity.price)}

    async def update(self, product_id: int, data: dict) -> dict:
        """Atualiza produto e invalida o cache correspondente."""
        entity = await self._repo.get(product_id)
        for key, value in data.items():
            setattr(entity, key, value)
        entity = await self._repo.update(entity)

        # Invalida somente a chave afetada
        await invalidate(f"product:{product_id}")

        return {"id": entity.id, "name": entity.name, "price": str(entity.price)}

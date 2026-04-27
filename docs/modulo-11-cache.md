# Módulo 11 — Cache com Redis

## Visão Geral

Neste módulo implementamos **cache assíncrono** com Redis usando o padrão **cache-aside**, invalidação inteligente e um decorator reutilizável para o FastAPI.

---

## 1. Por que Cache e Quando Usar

| Cenário | Sem cache | Com cache |
|---------|-----------|-----------|
| Lista de produtos (100 req/s) | 100 queries SQL/s | 1 query SQL + 99 hits Redis |
| Dados do usuário logado | Query a cada request | 1 query + TTL de 5min |
| Dados que mudam a cada request | ❌ Não cachear | — |

**Regra prática**: cachear dados lidos com frequência e alterados com pouca frequência.

### Quando **NÃO** cachear

- Dados que mudam a cada requisição (saldo em tempo real)
- Dados sensíveis que não devem persistir (tokens temporários)
- Queries já rápidas (< 5ms) — o overhead do Redis não compensa

---

## 2. Redis — Conceitos Essenciais

| Conceito | Descrição |
|----------|-----------|
| **Strings** | Tipo mais simples — `SET key value` / `GET key` |
| **Hashes** | Dicionários — `HSET user:1 name "João"` |
| **TTL** | Time-To-Live — expiração automática da chave |
| **Pub/Sub** | Mensageria leve entre serviços |
| **Key patterns** | Prefixos como `products:*`, `orders:user:42:*` |

---

## 3. Conexão Async com redis-py

```python
# order_api/infra/redis.py
import redis.asyncio as redis

_pool: redis.ConnectionPool | None = None
_client: redis.Redis | None = None


async def init_redis(url: str) -> redis.Redis:
    """Inicializa o connection pool async do Redis."""
    global _pool, _client
    _pool = redis.ConnectionPool.from_url(
        url,
        max_connections=20,
        decode_responses=True,  # retorna str ao invés de bytes
    )
    _client = redis.Redis(connection_pool=_pool)
    return _client


async def get_redis() -> redis.Redis:
    """Retorna o client Redis (para injeção de dependência)."""
    if _client is None:
        raise RuntimeError("Redis não inicializado. Chame init_redis() primeiro.")
    return _client


async def close_redis():
    """Fecha o connection pool (chamado no shutdown)."""
    if _client:
        await _client.aclose()
```

### Integração com Lifespan

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = await load_settings()
    await init_redis(settings.redis_url)
    yield
    await close_redis()
```

---

## 4. Cache-Aside Pattern

O padrão mais comum para cache de leitura:

```
1. Client pede dados
2. Verifica cache (Redis)
3. Cache HIT → retorna direto
4. Cache MISS → busca no banco → grava no cache → retorna
```

### Implementação como Decorator

```python
# order_api/core/cache.py
import json
import functools
import logging
from typing import Callable

import redis.asyncio as redis

logger = logging.getLogger(__name__)


def cached(
    prefix: str,
    ttl_seconds: int = 300,
    key_builder: Callable[..., str] | None = None,
):
    """
    Decorator cache-aside para funções async.
    
    Args:
        prefix: Prefixo da chave Redis (ex: "products")
        ttl_seconds: Tempo de expiração em segundos
        key_builder: Função custom para gerar a chave. 
                     Recebe os mesmos args da função decorada.
    """

    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # Obtém o client Redis do primeiro arg (self) ou kwargs
            redis_client: redis.Redis | None = kwargs.get("redis_client")
            if redis_client is None and hasattr(args[0], "_redis"):
                redis_client = args[0]._redis

            if redis_client is None:
                # Sem Redis disponível — executa direto
                return await func(*args, **kwargs)

            # Monta a chave
            if key_builder:
                cache_key = f"{prefix}:{key_builder(*args, **kwargs)}"
            else:
                # Usa args posicionais (ignora self)
                key_parts = [str(a) for a in args[1:]]
                cache_key = f"{prefix}:{':'.join(key_parts)}"

            # Tenta o cache
            try:
                cached_value = await redis_client.get(cache_key)
                if cached_value is not None:
                    logger.debug("Cache HIT: %s", cache_key)
                    return json.loads(cached_value)
            except Exception:
                logger.warning("Falha ao ler cache: %s", cache_key, exc_info=True)

            # Cache MISS — busca no banco
            result = await func(*args, **kwargs)

            # Grava no cache
            try:
                await redis_client.setex(
                    cache_key,
                    ttl_seconds,
                    json.dumps(result, default=str),
                )
                logger.debug("Cache SET: %s (TTL=%ds)", cache_key, ttl_seconds)
            except Exception:
                logger.warning("Falha ao gravar cache: %s", cache_key, exc_info=True)

            return result

        return wrapper
    return decorator
```

---

## 5. Uso no ProductService

```python
class ProductService:
    def __init__(self, repo: ProductRepository, redis_client: redis.Redis):
        self._repo = repo
        self._redis = redis_client

    @cached(prefix="products", ttl_seconds=600)
    async def get_by_id(self, product_id: int) -> dict | None:
        product = await self._repo.get_by_id(product_id)
        if product is None:
            return None
        return {
            "id": product.id,
            "name": product.name,
            "price": product.price,
        }

    @cached(prefix="products:list", ttl_seconds=300)
    async def get_all(self) -> list[dict]:
        products = await self._repo.get_all()
        return [
            {"id": p.id, "name": p.name, "price": p.price}
            for p in products
        ]

    async def create(self, data: dict) -> dict:
        product = await self._repo.create(Product(**data))
        # Invalida o cache da lista
        await self._redis.delete("products:list:")
        return {"id": product.id, "name": product.name}
```

---

## 6. Estratégias de Invalidação

| Estratégia | Como funciona | Quando usar |
|-----------|---------------|-------------|
| **TTL** | Chave expira automaticamente | Dados que toleram stale (catálogo) |
| **Event-based** | Invalida no write (create/update/delete) | Dados que precisam ser fresh |
| **Pattern-based** | `SCAN` + `DEL` por prefixo | Invalidar todas as variantes |

### Invalidação por Pattern

```python
async def invalidate_pattern(redis_client: redis.Redis, pattern: str):
    """Invalida todas as chaves que casam com o pattern."""
    cursor = 0
    while True:
        cursor, keys = await redis_client.scan(cursor, match=pattern, count=100)
        if keys:
            await redis_client.delete(*keys)
        if cursor == 0:
            break
```

Uso:

```python
# Invalida todos os caches de produtos
await invalidate_pattern(redis_client, "products:*")
```

---

## 7. Health Check do Redis

```python
async def redis_health_check(redis_client: redis.Redis) -> dict:
    """Verifica se o Redis está acessível."""
    try:
        await redis_client.ping()
        return {"redis": "healthy"}
    except Exception as e:
        return {"redis": "unhealthy", "error": str(e)}
```

Integre com o endpoint `/health`:

```python
@router.get("/health")
async def health(redis_client: redis.Redis = Depends(get_redis)):
    redis_status = await redis_health_check(redis_client)
    return {"status": "ok", **redis_status}
```

---

## 8. Boas Práticas

1. **Sempre defina TTL** — nunca cache sem expiração (risco de dados eternamente stale)
2. **Prefixos consistentes** — `{entidade}:{id}` ex: `products:42`
3. **Serialização** — use JSON (legível e debugável); evite pickle (inseguro)
4. **Graceful degradation** — se Redis cair, a app continua (fallback para banco)
5. **Não cachear erros** — retorne `None` e não grave no cache
6. **Monitore hit rate** — métricas de HIT/MISS ajudam a calibrar TTL

---

## Resumo

| Conceito | Implementação |
|----------|---------------|
| Client async | `redis.asyncio` com `ConnectionPool` |
| Padrão | Cache-aside (read-through manual) |
| Decorator | `@cached(prefix, ttl_seconds)` |
| Invalidação | TTL + event-based + pattern-based |
| Health check | `redis.ping()` |

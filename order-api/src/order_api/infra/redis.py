"""Infraestrutura Redis — connection pool async."""

import logging

from redis.asyncio import Redis

from order_api.config.settings import Settings

logger = logging.getLogger("order_api")

_redis: Redis | None = None


async def init_redis(settings: Settings) -> None:
    """Cria o pool de conexões Redis."""
    global _redis
    _redis = Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        password=settings.redis_password,
        db=settings.redis_db,
        decode_responses=True,
    )
    await _redis.ping()
    logger.info(
        "Redis connected", extra={"custom_dimensions": {"host": settings.redis_host}}
    )


async def close_redis() -> None:
    """Fecha conexões Redis."""
    global _redis
    if _redis:
        await _redis.aclose()
        _redis = None
        logger.info("Redis connection closed")


def get_redis() -> Redis:
    """Dependency — retorna a instância Redis."""
    if _redis is None:
        raise RuntimeError("Redis not initialized. Call init_redis() first.")
    return _redis

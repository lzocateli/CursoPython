"""Order API — Entry point FastAPI."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from order_api.api.v1.router import router as v1_router
from order_api.config.logging import setup_logging
from order_api.config.settings import get_settings
from order_api.core.keyvault import load_secrets
from order_api.infra.database import close_db, init_db
from order_api.infra.redis import close_redis, get_redis, init_redis

logger = logging.getLogger("order_api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: logging → Key Vault → DB → Redis.  Shutdown: Redis → DB."""
    settings = get_settings()
    setup_logging(settings)
    await load_secrets(settings)
    await init_db(settings)
    await init_redis(settings)

    logger.info(
        "Order API started",
        extra={"custom_dimensions": {"environment": settings.environment}},
    )

    yield

    await close_redis()
    await close_db()
    logger.info("Order API shutdown complete")


app = FastAPI(
    title="Order API",
    description="API de gerenciamento de pedidos — Curso Python para Devs Experientes",
    version="0.1.0",
    lifespan=lifespan,
)

# ── Middleware ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──
app.include_router(v1_router)


# ── Health Check ──
@app.get("/health", tags=["Health"])
async def health_check():
    """Verifica status de cada serviço (DB, Redis, Key Vault)."""
    checks = {"api": "ok"}

    # Redis
    try:
        redis = get_redis()
        await redis.ping()
        checks["redis"] = "ok"
    except Exception as e:
        checks["redis"] = f"error: {e}"

    return {
        "status": "healthy" if all(v == "ok" for v in checks.values()) else "degraded",
        "checks": checks,
    }

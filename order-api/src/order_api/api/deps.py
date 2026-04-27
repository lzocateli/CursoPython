"""Dependencies compartilhadas entre routers."""

from fastapi import Depends
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from order_api.config.settings import Settings, get_settings
from order_api.core.security import get_current_user, require_role
from order_api.infra.database import get_db
from order_api.infra.redis import get_redis
from order_api.repositories.order_repository import OrderRepository
from order_api.repositories.product_repository import ProductRepository
from order_api.repositories.user_repository import UserRepository
from order_api.services.order_service import OrderService
from order_api.services.product_service import ProductService
from order_api.services.user_service import UserService

# ── Repositories ──


async def get_user_repository(
    session: AsyncSession = Depends(get_db),
) -> UserRepository:
    return UserRepository(session)


async def get_product_repository(
    session: AsyncSession = Depends(get_db),
) -> ProductRepository:
    return ProductRepository(session)


async def get_order_repository(
    session: AsyncSession = Depends(get_db),
) -> OrderRepository:
    return OrderRepository(session)


# ── Services ──


async def get_user_service(
    repo: UserRepository = Depends(get_user_repository),
    settings: Settings = Depends(get_settings),
) -> UserService:
    return UserService(repo, settings)


async def get_product_service(
    repo: ProductRepository = Depends(get_product_repository),
    redis: Redis = Depends(get_redis),
) -> ProductService:
    return ProductService(repo, redis)


async def get_order_service(
    order_repo: OrderRepository = Depends(get_order_repository),
    product_repo: ProductRepository = Depends(get_product_repository),
) -> OrderService:
    return OrderService(order_repo, product_repo)


# Re-exports para conveniência dos routers
__all__ = [
    "get_current_user",
    "get_order_service",
    "get_product_service",
    "get_settings",
    "get_user_service",
    "require_role",
]

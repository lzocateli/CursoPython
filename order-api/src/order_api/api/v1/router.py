"""Router agregador — registra todos os routers v1."""

from fastapi import APIRouter

from order_api.api.v1.auth import router as auth_router
from order_api.api.v1.orders import router as orders_router
from order_api.api.v1.products import router as products_router

router = APIRouter(prefix="/api/v1")

router.include_router(auth_router, prefix="/auth", tags=["Auth"])
router.include_router(products_router, prefix="/products", tags=["Products"])
router.include_router(orders_router, prefix="/orders", tags=["Orders"])

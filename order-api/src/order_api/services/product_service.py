"""Service — Product (CRUD com cache Redis)."""

import json
import logging

from redis.asyncio import Redis

from order_api.domain.models.product import Product
from order_api.domain.schemas.product import ProductCreate, ProductUpdate
from order_api.repositories.product_repository import ProductRepository

logger = logging.getLogger("order_api")

CACHE_PREFIX = "product"
CACHE_TTL = 300  # 5 minutos


class ProductService:
    def __init__(self, repo: ProductRepository, redis: Redis) -> None:
        self._repo = repo
        self._redis = redis

    async def get_by_id(self, product_id: int) -> Product | None:
        """Busca produto por ID com cache-aside."""
        cache_key = f"{CACHE_PREFIX}:{product_id}"

        # Tenta ler do cache
        cached = await self._redis.get(cache_key)
        if cached is not None:
            logger.debug("Cache HIT: %s", cache_key)
            # Retorna do banco para manter a tipagem consistente
            # (cache é usado para validação de existência rápida)
            return await self._repo.get(product_id)

        product = await self._repo.get(product_id)

        # Popula cache
        if product:
            await self._redis.setex(
                cache_key,
                CACHE_TTL,
                json.dumps({"id": product.id, "name": product.name}),
            )
            logger.debug("Cache MISS → populated: %s", cache_key)

        return product

    async def get_all(
        self, skip: int = 0, limit: int = 100
    ) -> tuple[list[Product], int]:
        """Lista produtos paginados."""
        products = await self._repo.get_all(skip=skip, limit=limit)
        total = await self._repo.count()
        return products, total

    async def create(self, data: ProductCreate) -> Product:
        """Cria um novo produto."""
        product = Product(
            name=data.name,
            description=data.description,
            price=data.price,
            stock=data.stock,
            category=data.category,
        )
        product = await self._repo.create(product)
        logger.info(
            "Product created", extra={"custom_dimensions": {"product_id": product.id}}
        )
        return product

    async def update(self, product_id: int, data: ProductUpdate) -> Product:
        """Atualiza um produto e invalida cache."""
        product = await self._repo.get(product_id)
        if not product:
            from fastapi import HTTPException, status

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Produto não encontrado"
            )

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)

        product = await self._repo.update(product)

        # Invalida cache
        await self._redis.delete(f"{CACHE_PREFIX}:{product_id}")
        logger.info(
            "Product updated + cache invalidated",
            extra={"custom_dimensions": {"product_id": product_id}},
        )

        return product

    async def delete(self, product_id: int) -> None:
        """Remove um produto e invalida cache."""
        product = await self._repo.get(product_id)
        if not product:
            from fastapi import HTTPException, status

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Produto não encontrado"
            )

        await self._repo.delete(product)
        await self._redis.delete(f"{CACHE_PREFIX}:{product_id}")
        logger.info(
            "Product deleted", extra={"custom_dimensions": {"product_id": product_id}}
        )

    async def search_by_category(
        self, category: str, skip: int = 0, limit: int = 100
    ) -> list[Product]:
        return await self._repo.search_by_category(category, skip=skip, limit=limit)

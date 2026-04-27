"""Repository — Product."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from order_api.domain.models.product import Product
from order_api.repositories.base import BaseRepository


class ProductRepository(BaseRepository[Product]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Product, session)

    async def search_by_category(
        self, category: str, skip: int = 0, limit: int = 100
    ) -> list[Product]:
        stmt = (
            select(Product)
            .where(Product.category == category, Product.is_active.is_(True))
            .offset(skip)
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def search_by_name(
        self, name: str, skip: int = 0, limit: int = 100
    ) -> list[Product]:
        stmt = (
            select(Product)
            .where(Product.name.ilike(f"%{name}%"), Product.is_active.is_(True))
            .offset(skip)
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

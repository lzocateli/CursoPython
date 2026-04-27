"""
Módulo 07 — Repositório Genérico Assíncrono
=============================================
Demonstra o padrão Repository com generics do Python.
BaseRepository[T] oferece CRUD completo com SQLAlchemy async.
ProductRepository mostra como estender com consultas específicas.
"""

from typing import Generic, List, Optional, Type, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from orm_models import Base, Product

# TypeVar vinculado à classe Base do SQLAlchemy
T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    """Repositório genérico com operações CRUD assíncronas."""

    def __init__(self, session: AsyncSession, model: Type[T]) -> None:
        self._session = session
        self._model = model

    async def get(self, entity_id: int) -> Optional[T]:
        """Busca uma entidade pelo ID."""
        return await self._session.get(self._model, entity_id)

    async def get_all(self, *, skip: int = 0, limit: int = 100) -> List[T]:
        """Retorna lista paginada de entidades."""
        stmt = select(self._model).offset(skip).limit(limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, entity: T) -> T:
        """Persiste uma nova entidade e retorna com ID gerado."""
        self._session.add(entity)
        await self._session.flush()   # gera o ID sem commitar
        await self._session.refresh(entity)
        return entity

    async def update(self, entity: T) -> T:
        """Atualiza uma entidade já rastreada pela sessão."""
        await self._session.flush()
        await self._session.refresh(entity)
        return entity

    async def delete(self, entity: T) -> None:
        """Remove uma entidade do banco."""
        await self._session.delete(entity)
        await self._session.flush()


# --- Repositório concreto com consultas específicas ---

class ProductRepository(BaseRepository[Product]):
    """Repositório de produtos com busca por categoria."""

    def __init__(self, session: AsyncSession) -> None:
        # Passa o model fixo para o repositório base
        super().__init__(session, Product)

    async def search_by_category(
        self, category: str, *, skip: int = 0, limit: int = 50
    ) -> List[Product]:
        """Busca produtos filtrados por categoria (case-insensitive)."""
        stmt = (
            select(Product)
            .where(Product.category.ilike(f"%{category}%"))
            .offset(skip)
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())


# --- Exemplo de uso (ilustrativo) ---
# async with async_session() as session:
#     repo = ProductRepository(session)
#     produto = Product(name="Teclado", category="Periféricos", price=149.90, stock=50)
#     produto = await repo.create(produto)
#     perifericos = await repo.search_by_category("periféricos")
#     await session.commit()

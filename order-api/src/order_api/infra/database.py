"""Infraestrutura de banco de dados — engines e sessions async."""

import logging
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from order_api.config.settings import Settings

logger = logging.getLogger("order_api")

# Singletons inicializados no lifespan
_sqlserver_session_factory: async_sessionmaker[AsyncSession] | None = None
_oracle_session_factory: async_sessionmaker[AsyncSession] | None = None


async def init_db(settings: Settings) -> None:
    """Cria engines e session factories para SQL Server e Oracle."""
    global _sqlserver_session_factory, _oracle_session_factory

    sqlserver_engine = create_async_engine(
        settings.sqlserver_url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_recycle=settings.db_pool_recycle,
        pool_pre_ping=True,
        echo=settings.db_echo,
    )
    _sqlserver_session_factory = async_sessionmaker(
        sqlserver_engine, expire_on_commit=False
    )

    oracle_engine = create_async_engine(
        settings.oracle_url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_recycle=settings.db_pool_recycle,
        pool_pre_ping=True,
        echo=settings.db_echo,
    )
    _oracle_session_factory = async_sessionmaker(oracle_engine, expire_on_commit=False)

    logger.info(
        "Database engines initialized",
        extra={"custom_dimensions": {"databases": "sqlserver,oracle"}},
    )


async def close_db() -> None:
    """Descarta engines e libera conexões."""
    global _sqlserver_session_factory, _oracle_session_factory

    if _sqlserver_session_factory:
        await _sqlserver_session_factory.kw["bind"].dispose()
        _sqlserver_session_factory = None

    if _oracle_session_factory:
        await _oracle_session_factory.kw["bind"].dispose()
        _oracle_session_factory = None

    logger.info("Database engines disposed")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency generator — fornece uma AsyncSession (SQL Server) por request."""
    if _sqlserver_session_factory is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")

    async with _sqlserver_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_oracle_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency generator — fornece uma AsyncSession (Oracle) por request."""
    if _oracle_session_factory is None:
        raise RuntimeError("Oracle database not initialized. Call init_db() first.")

    async with _oracle_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise

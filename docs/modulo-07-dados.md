# Módulo 07 — Acesso a Dados: Oracle e SQL Server

## Visão Geral

Neste módulo cobrimos o acesso assíncrono a bancos de dados relacionais usando **SQLAlchemy 2.0** com drivers nativos para Oracle e SQL Server, migrações com Alembic e o padrão Repository genérico.

---

## 1. SQLAlchemy 2.0 Async — Engine e Session

O SQLAlchemy 2.0 introduziu suporte nativo a `async/await` via `create_async_engine` e `AsyncSession`.

```python
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# Oracle (oracledb)
engine = create_async_engine(
    "oracle+oracledb_async://ORDER_API:senha@localhost:1521/?service_name=FREEPDB1",
    pool_size=5,
    max_overflow=10,
    pool_recycle=300,
)

# SQL Server (aioodbc + FreeTDS)
engine = create_async_engine(
    "mssql+aioodbc://sa:senha@localhost:1433/ORDER_DB"
    "?driver=FreeTDS&TDS_Version=7.4",
    pool_size=5,
    max_overflow=10,
)

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)
```

> **Connection Pool**: `pool_size` define conexões permanentes; `max_overflow` permite picos temporários. `pool_recycle` evita conexões "mortas" em firewalls.

---

## 2. Modelos ORM — Mapped e mapped_column

O SQLAlchemy 2.0 usa `Mapped` e `mapped_column` para tipagem estática completa.

```python
from datetime import datetime
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"
    __table_args__ = {"schema": "order_api"}  # schema dedicado

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    price: Mapped[float] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # Relacionamento 1:N — um produto aparece em vários itens de pedido
    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="product")
```

### Relacionamentos

| Tipo | Exemplo | Implementação |
|------|---------|---------------|
| **1:N** | Order → OrderItems | `relationship()` + `ForeignKey` |
| **N:N** | Order ↔ Tags | Tabela associativa + `secondary=` |

```python
class Order(Base):
    __tablename__ = "orders"
    __table_args__ = {"schema": "order_api"}

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("order_api.users.id"))
    status: Mapped[str] = mapped_column(String(20), default="pending")

    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )
```

---

## 3. Schemas Dedicados

Cada banco usa um schema isolado para a aplicação:

| Banco | Schema/User | Detalhes |
|-------|-------------|----------|
| **SQL Server** | DB: `ORDER_DB`, schema: `order_api` | `CREATE SCHEMA order_api` dentro do DB |
| **Oracle** | User/schema: `ORDER_API` | No Oracle, user = schema |

Em todos os models, use `__table_args__ = {"schema": "order_api"}` para que o Alembic gere DDL no schema correto.

---

## 4. Drivers

| Banco | Driver | Pacote PyPI | Connection String |
|-------|--------|-------------|-------------------|
| Oracle | oracledb (modo thin) | `oracledb` | `oracle+oracledb_async://user:pass@host:1521/?service_name=XE` |
| SQL Server | aioodbc + FreeTDS | `aioodbc` | `mssql+aioodbc://user:pass@host:1433/DB?driver=FreeTDS` |

> **Oracle Thin Mode**: não precisa de Oracle Client instalado. O driver `oracledb` se conecta direto via TCP.

---

## 5. Migrações com Alembic Async

O `env.py` do Alembic precisa ser adaptado para funcionar com engine async:

```python
# alembic/env.py (trecho essencial)
from sqlalchemy.ext.asyncio import create_async_engine
from order_api.domain.models.base import Base
from order_api.config.settings import get_settings

target_metadata = Base.metadata

async def run_async_migrations():
    settings = get_settings()
    engine = create_async_engine(settings.database_url)

    async with engine.connect() as conn:
        await conn.run_sync(do_run_migrations)

    await engine.dispose()

def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()
```

Comandos mais usados:

```powershell
# Gerar migration
alembic revision --autogenerate -m "add products table"

# Aplicar migrations
alembic upgrade head

# Voltar uma versão
alembic downgrade -1
```

---

## 6. Repository Pattern Genérico Async

O Repository abstrai o acesso a dados e permite trocar o banco sem alterar a lógica de negócio.

```python
from typing import TypeVar, Generic, Type, Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from order_api.domain.models.base import Base

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    """Repository genérico async — CRUD completo."""

    def __init__(self, session: AsyncSession, model: Type[T]):
        self._session = session
        self._model = model

    async def get_by_id(self, id: int) -> T | None:
        return await self._session.get(self._model, id)

    async def get_all(self, skip: int = 0, limit: int = 100) -> Sequence[T]:
        stmt = select(self._model).offset(skip).limit(limit)
        result = await self._session.execute(stmt)
        return result.scalars().all()

    async def create(self, entity: T) -> T:
        self._session.add(entity)
        await self._session.flush()
        await self._session.refresh(entity)
        return entity

    async def update(self, entity: T) -> T:
        await self._session.merge(entity)
        await self._session.flush()
        return entity

    async def delete(self, entity: T) -> None:
        await self._session.delete(entity)
        await self._session.flush()
```

Uso concreto:

```python
class ProductRepository(BaseRepository[Product]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, Product)

    async def find_by_name(self, name: str) -> Sequence[Product]:
        stmt = select(Product).where(Product.name.ilike(f"%{name}%"))
        result = await self._session.execute(stmt)
        return result.scalars().all()
```

---

## 7. Unit of Work

O padrão Unit of Work encapsula a session e garante commit/rollback atômico:

```python
class UnitOfWork:
    def __init__(self, session_factory: async_sessionmaker):
        self._session_factory = session_factory

    async def __aenter__(self):
        self.session = self._session_factory()
        self.products = ProductRepository(self.session)
        self.orders = OrderRepository(self.session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.session.rollback()
        await self.session.close()

    async def commit(self):
        await self.session.commit()
```

---

## 8. CloudBeaver — UI Web para Banco

O Docker Compose inclui o **CloudBeaver** (porta `8978`) como interface web para visualizar e consultar os bancos Oracle e SQL Server.

Acesso: `http://localhost:8978` — configure a conexão apontando para `oracle:1521` ou `sqlserver:1433` (nomes dos serviços Docker).

---

## Resumo

| Conceito | Ferramenta |
|----------|------------|
| ORM async | SQLAlchemy 2.0 + `Mapped`/`mapped_column` |
| Migrations | Alembic (async `env.py`) |
| Driver Oracle | `oracledb` (thin mode) |
| Driver SQL Server | `aioodbc` + FreeTDS |
| Padrão de acesso | Repository genérico + Unit of Work |
| UI de banco | CloudBeaver `:8978` |

# Módulo 06 — Estrutura de Projeto Complexo

> Como organizar uma API profissional em camadas — aplicado ao order-api.

---

## 1. Arquitetura em Camadas

```
Request HTTP
    │
    ▼
┌─────────┐
│   API   │  ← Rotas, validação, autenticação
├─────────┤
│ Service │  ← Regras de negócio, orquestração
├─────────┤
│  Repo   │  ← Acesso a dados (queries)
├─────────┤
│  Infra  │  ← Banco, cache, conexões externas
└─────────┘
    │
    ▼
  Database
```

**Princípio**: cada camada só conhece a camada imediatamente abaixo.

---

## 2. Estrutura Completa do order-api

```
order-api/
├── alembic.ini                 # Config do Alembic (migrações)
├── docker-compose.yml          # Orquestração dos containers
├── Dockerfile                  # Build da imagem da API
├── pyproject.toml              # Dependências e config (UV)
├── README.md                   # Documentação do projeto
│
├── alembic/                    # Migrações de banco de dados
│   ├── env.py                  #   Config do ambiente Alembic
│   └── versions/
│       └── 001_initial.py      #   Primeira migração
│
├── scripts/                    # Scripts de inicialização
│   ├── oracle/
│   │   └── init.sql            #   Schema inicial Oracle
│   └── sqlserver/
│       └── init.sql            #   Schema inicial SQL Server
│
├── src/
│   └── order_api/              # Pacote principal da aplicação
│       ├── __init__.py
│       ├── main.py             # Ponto de entrada — cria o app FastAPI
│       │
│       ├── api/                # CAMADA API — rotas e endpoints
│       │   ├── __init__.py
│       │   ├── deps.py         #   Funções Depends() (DI)
│       │   └── v1/
│       │       ├── __init__.py
│       │       ├── auth.py     #   Endpoints de autenticação
│       │       ├── orders.py   #   Endpoints de pedidos
│       │       ├── products.py #   Endpoints de produtos
│       │       └── router.py   #   Agregador de rotas v1
│       │
│       ├── config/             # CONFIGURAÇÃO — settings centralizados
│       │   ├── __init__.py
│       │   ├── logging.py      #   Config de logging estruturado
│       │   └── settings.py     #   Pydantic Settings (env vars)
│       │
│       ├── core/               # CORE — utilitários transversais
│       │   ├── __init__.py
│       │   ├── cache.py        #   Abstração de cache (Redis)
│       │   ├── keyvault.py     #   Integração Azure Key Vault
│       │   └── security.py     #   JWT, hashing de senhas
│       │
│       ├── domain/             # DOMÍNIO — modelos e contratos
│       │   ├── __init__.py
│       │   ├── models/         #   Modelos ORM (SQLAlchemy)
│       │   │   ├── __init__.py
│       │   │   ├── base.py     #     Classe base dos models
│       │   │   ├── order.py    #     Model Order
│       │   │   ├── product.py  #     Model Product
│       │   │   └── user.py     #     Model User
│       │   └── schemas/        #   Schemas API (Pydantic)
│       │       ├── __init__.py
│       │       ├── order.py    #     Schemas de pedido
│       │       ├── product.py  #     Schemas de produto
│       │       ├── token.py    #     Schemas de token JWT
│       │       └── user.py     #     Schemas de usuário
│       │
│       ├── infra/              # INFRA — conexões externas
│       │   ├── __init__.py
│       │   ├── database.py     #   Engine e session SQLAlchemy
│       │   └── redis.py        #   Conexão Redis
│       │
│       ├── repositories/       # REPOSITÓRIOS — acesso a dados
│       │   ├── __init__.py
│       │   ├── base.py         #   Repository genérico (CRUD)
│       │   ├── order_repository.py
│       │   ├── product_repository.py
│       │   └── user_repository.py
│       │
│       └── services/           # SERVIÇOS — regras de negócio
│           ├── __init__.py
│           ├── order_service.py
│           ├── product_service.py
│           └── user_service.py
│
└── tests/                      # TESTES
    ├── __init__.py
    ├── conftest.py             # Fixtures compartilhadas
    ├── integration/            # Testes de integração (HTTP)
    │   ├── test_auth_api.py
    │   ├── test_orders_api.py
    │   └── test_products_api.py
    └── unit/                   # Testes unitários
        ├── test_order_service.py
        ├── test_product_service.py
        └── test_security.py
```

---

## 3. Fluxo de Dependência

```
┌──────────────────────────────────────────────────────┐
│                    main.py                            │
│              (cria app FastAPI)                       │
└──────────────┬───────────────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────────────────┐
│                 api/v1/router.py                      │
│        (agrega rotas: products, orders, auth)         │
└──────┬──────────────┬──────────────┬─────────────────┘
       │              │              │
       ▼              ▼              ▼
  products.py    orders.py      auth.py
  (endpoints)    (endpoints)    (endpoints)
       │              │              │
       │    Depends()  │   Depends()  │  Depends()
       ▼              ▼              ▼
┌──────────────────────────────────────────────────────┐
│                    api/deps.py                        │
│         (fábricas de dependências)                    │
│   get_db → get_xxx_repo → get_xxx_service            │
└──────┬──────────────┬────────────────────────────────┘
       │              │
       ▼              ▼
┌────────────┐  ┌─────────────┐
│  services/ │  │repositories/│
│  (regras)  │→ │  (queries)  │
└────────────┘  └──────┬──────┘
                       │
                       ▼
               ┌──────────────┐
               │    infra/    │
               │ (database,   │
               │  redis)      │
               └──────────────┘
```

---

## 4. Regras de Dependência entre Camadas

| Camada         | Pode importar de          | NÃO pode importar de     |
|----------------|---------------------------|---------------------------|
| `api/`         | services, schemas, core   | repositories, infra, models |
| `services/`    | repositories, schemas, models, core | api, infra       |
| `repositories/`| models, infra             | api, services, schemas    |
| `infra/`       | config                    | api, services, repos, domain |
| `domain/`      | (nada — é a base)         | api, services, repos, infra |
| `config/`      | (nada — é a base)         | tudo acima                |

**Regra de ouro**: dependências fluem **de cima para baixo**. Nunca de baixo para cima.

---

## 5. Models (ORM) vs Schemas (API)

### Model — SQLAlchemy (camada `domain/models/`)

Representa uma **tabela no banco de dados**:

```python
# domain/models/product.py
from sqlalchemy import String, Float, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from .base import Base

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    price: Mapped[float] = mapped_column(Float)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
```

### Schema — Pydantic (camada `domain/schemas/`)

Representa os **contratos da API** (entrada e saída):

```python
# domain/schemas/product.py
from pydantic import BaseModel, Field, ConfigDict

class ProductCreate(BaseModel):
    """Dados para criar um produto (entrada)."""
    name: str = Field(min_length=1, max_length=200)
    price: float = Field(gt=0)

class ProductUpdate(BaseModel):
    """Dados para atualizar (todos opcionais)."""
    name: str | None = None
    price: float | None = Field(default=None, gt=0)

class ProductRead(BaseModel):
    """Dados retornados ao cliente (saída)."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price: float
    is_active: bool
```

### Comparação

| Aspecto          | Model (SQLAlchemy)        | Schema (Pydantic)         |
|------------------|---------------------------|---------------------------|
| Propósito        | Mapear tabela do banco    | Contrato da API           |
| Validação        | Constraints do banco      | Validação em runtime      |
| Serialização     | Não (objeto ORM)          | `.model_dump_json()`      |
| Campos sensíveis | `password_hash` presente  | **Nunca** exposto         |
| Usado em         | Repository                | API (request/response)    |

---

## 6. Exemplo Prático — Fluxo Completo

**`POST /api/v1/products`** → Criar produto:

```
1. Request JSON chega no endpoint (api/v1/products.py)
2. FastAPI valida o body com ProductCreate (schema)
3. Depends() injeta ProductService
4. ProductService chama ProductRepository.create()
5. ProductRepository cria Product (model) e persiste no banco
6. Model é convertido para ProductRead (schema) na resposta
7. Response JSON é enviado ao cliente
```

```python
# api/v1/products.py
@router.post("/", response_model=ProductRead, status_code=201)
async def criar(
    dados: ProductCreate,                                    # 2. Schema valida
    service: ProductService = Depends(get_product_service),  # 3. DI
):
    return await service.criar(dados)                        # 4-6. Service → Repo → DB

# services/product_service.py
class ProductService:
    def __init__(self, repo: ProductRepository):
        self.repo = repo

    async def criar(self, dados: ProductCreate) -> Product:
        produto = Product(**dados.model_dump())               # Schema → Model
        return await self.repo.create(produto)                # Persiste

# repositories/product_repository.py
class ProductRepository(BaseRepository[Product]):
    async def create(self, produto: Product) -> Product:
        self.db.add(produto)
        await self.db.commit()
        await self.db.refresh(produto)
        return produto
```

---

## Resumo

| Pasta            | Responsabilidade                    | Depende de               |
|------------------|-------------------------------------|--------------------------|
| `api/`           | Rotas, validação, DI                | services, schemas        |
| `services/`      | Regras de negócio                   | repositories, domain     |
| `repositories/`  | Queries e persistência              | models, infra            |
| `infra/`         | Conexões (DB, Redis)                | config                   |
| `domain/models/` | Tabelas ORM                         | (nada)                   |
| `domain/schemas/`| Contratos da API                    | (nada)                   |
| `config/`        | Settings e logging                  | (nada)                   |
| `core/`          | Segurança, cache, utilitários       | config                   |

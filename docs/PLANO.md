# Curso Python para Devs Experientes — Plano Completo

> **Público-alvo:** Desenvolvedores seniores com experiência em outras linguagens (C#, Java, TypeScript, etc.) que precisam produzir APIs REST profissionais com Python.
>
> **Abordagem:** Prática e direta — sem repetir conceitos de programação que o aluno já domina. Foco nas diferenças, idiomas e ecossistema Python.

### Ambiente de Desenvolvimento

| Item              | Valor                                                                 |
|-------------------|-----------------------------------------------------------------------|
| **SO**            | Windows 11                                                            |
| **Shell**         | PowerShell 7+ (todos os comandos do curso usam sintaxe PowerShell)    |
| **Dados Docker**  | `$env:APPDATA\order-api\` (bind mounts fora do projeto)             |
| **Caminho real**  | `C:\Users\<user>\AppData\Roaming\order-api\`                    |

> **Por que `$env:APPDATA`?** Manter os dados persistidos dos containers (SQL Server, Oracle, Redis, CloudBeaver) **fora da árvore do projeto** evita que dados binários pesados entrem no git, no build context do Docker e no indexador do VS Code. O `docker-compose.yml` usa a variável de ambiente `DATA_DIR` para resolver o caminho.
>
> Para criar a pasta de dados:
>
> ```powershell
> New-Item -ItemType Directory -Path "$env:APPDATA\order-api\sqlserver",
>     "$env:APPDATA\order-api\oracle",
>     "$env:APPDATA\order-api\redis",
>     "$env:APPDATA\order-api\cloudbeaver" -Force
> ```

---

## Índice de Módulos

| #  | Módulo                                    | Foco Principal                                         |
|----|-------------------------------------------|--------------------------------------------------------|
| 01 | Python Essencial para Devs Experientes    | Sintaxe, tipos, funções, módulos                       |
| 02 | UV: Gerenciamento Moderno de Projetos     | uv init/add/sync/run/lock, pyproject.toml              |
| 03 | Anatomia de Classes e Métodos             | OOP, Protocols, Dataclasses, DI                        |
| 04 | Async/Await                               | Coroutines, event loop, TaskGroup                      |
| 05 | FastAPI: APIs REST Profissionais          | Rotas, Pydantic, Depends, Middleware                   |
| 06 | Estrutura de Projeto Complexo             | Arquitetura de pastas em camadas                       |
| 07 | Acesso a Dados: Oracle e SQL Server       | SQLAlchemy async, schemas dedicados, CloudBeaver       |
| 08 | Azure Key Vault (Uso Real)                | azure-identity, SecretClient async, pydantic-settings  |
| 09 | Logging Estruturado com App Insights      | OpenTelemetry distro, traces, KQL                      |
| 10 | Autenticação e Autorização                | JWT, OAuth2, RBAC, passlib                             |
| 11 | Cache com Redis                           | redis.asyncio, cache-aside, invalidação                |
| 12 | Frameworks e Libs do Ecossistema          | Mapa de referência rápida (~25 libs)                   |
| 13 | Projeto Completo: Order API               | Tudo integrado, containerizado com Docker Compose      |

---

## Módulo 01 — Python Essencial para Devs Experientes

**Objetivo:** Nivelar a sintaxe e os conceitos que diferem de outras linguagens.

### Conteúdo

1. **Tipagem dinâmica vs tipagem estática** — type hints com `typing` (Optional, Union, list[str], dict[str, int])
2. **Estruturas de dados nativas** — list, dict, set, tuple, frozenset, dataclasses
3. **Funções** — `*args`, `**kwargs`, decorators, closures, funções como first-class citizens
4. **Compreensões** — list/dict/set comprehensions, generator expressions
5. **Context managers** — `with` statement, `__enter__`/`__exit__`, `contextlib.asynccontextmanager`
6. **Exceções** — hierarquia de erros, `try/except/else/finally`, criação de exceções customizadas
7. **Módulos e pacotes** — `__init__.py`, imports relativos vs absolutos, `__all__`, circular imports
8. **Virtual environments** — conceito, por que existem, como o UV abstrai isso

### Comparativos com C#/Java

| Conceito          | C# / Java                   | Python                              |
|-------------------|------------------------------|--------------------------------------|
| Tipagem           | Estática, compilada          | Dinâmica, type hints opcionais       |
| Null              | `null` / `null`              | `None`                               |
| Interface         | `interface`                  | `Protocol` ou `ABC`                  |
| Enum              | `enum`                       | `enum.Enum`                          |
| Lambda            | `x => x + 1`                | `lambda x: x + 1`                   |
| String format     | `$"Hello {name}"`           | `f"Hello {name}"`                   |
| Package manager   | NuGet / Maven                | UV (pip/poetry são legados)          |
| Entry point       | `static void Main()`        | `if __name__ == "__main__":`         |

---

## Módulo 02 — UV: Gerenciamento Moderno de Projetos Python

**Objetivo:** Substituir pip/poetry/pipenv por UV em 100% do fluxo.

### Conteúdo

1. **O que é UV e por que usar** — comparativo de velocidade e funcionalidades vs pip, poetry, pipenv
2. **Instalação do UV** — `winget install astral-sh.uv` (Windows), `curl -LsSf https://astral.sh/uv/install.sh | sh` (Linux/Mac)
3. **`uv init`** — criando um projeto do zero, estrutura gerada
4. **`uv add` / `uv remove`** — gerenciamento de dependências (com e sem version constraints)
5. **`uv sync`** — instalação determinística a partir do lockfile
6. **`uv run`** — executar scripts e comandos dentro do venv gerenciado pelo UV
7. **`uv lock`** — gerar/atualizar o lockfile, reprodutibilidade
8. **`pyproject.toml`** — anatomia completa: `[project]`, `[tool.uv]`, `[tool.ruff]`, `[tool.pytest.ini_options]`
9. **Grupos de dependência** — `[dependency-groups]`: dev, test, prod

### Exemplo: pyproject.toml

```toml
[project]
name = "order-api"
version = "0.1.0"
description = "API de gerenciamento de pedidos"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.32.0",
    "sqlalchemy[asyncio]>=2.0.35",
    "pydantic>=2.10.0",
    "pydantic-settings>=2.6.0",
    "alembic>=1.14.0",
    "oracledb>=2.5.0",
    "aioodbc>=0.5.0",
    "redis>=5.2.0",
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.4",
    "httpx>=0.28.0",
    "azure-identity>=1.19.0",
    "azure-keyvault-secrets>=4.9.0",
    "azure-monitor-opentelemetry>=1.6.0",
    "structlog>=24.4.0",
]

[dependency-groups]
dev = [
    "ruff>=0.8.0",
    "mypy>=1.13.0",
    "pytest>=8.3.0",
    "pytest-asyncio>=0.25.0",
    "pytest-cov>=6.0.0",
]

[tool.uv]
dev-dependencies = ["ruff", "mypy", "pytest", "pytest-asyncio", "pytest-cov"]

[tool.ruff]
target-version = "py312"
line-length = 120

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W", "UP", "B", "SIM", "RUF"]

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

### Comandos Essenciais

```bash
uv init order-api              # Cria projeto
cd order-api
uv add fastapi uvicorn         # Adiciona dependências
uv add --group dev ruff pytest # Adiciona deps de dev
uv sync                        # Instala tudo
uv run uvicorn src.order_api.main:app --reload  # Roda a API
uv run pytest                  # Roda testes
uv run ruff check .            # Roda linter
```

---

## Módulo 03 — Anatomia de Classes e Métodos em Python

**Objetivo:** Mostrar como OOP funciona em Python vs C#/Java.

### Conteúdo

1. **Classes** — `__init__`, `self`, atributos de instância vs atributos de classe
2. **Herança** — simples e múltipla, MRO (Method Resolution Order), `super()`
3. **Métodos** — de instância (`self`), `@classmethod` (`cls`), `@staticmethod` (sem `self`/`cls`)
4. **Properties** — `@property`, getter/setter pythônico (sem getX/setX)
5. **Dunder methods** — `__str__`, `__repr__`, `__eq__`, `__hash__`, `__len__`, `__getitem__`
6. **Abstract Base Classes** — `abc.ABC`, `@abstractmethod`, forçando implementação
7. **Protocols** — structural subtyping (duck typing com type hints), comparativo com interfaces
8. **Dataclasses vs Pydantic models** — quando usar cada um
9. **Dependency Injection** — padrões em Python, como FastAPI resolve com `Depends()`

### Exemplo: Estrutura de uma Classe

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime


# ── Abstract Base Class (equivale a interface/abstract class em C#/Java) ──
class BaseEntity(ABC):
    """Entidade base com ID e timestamps."""

    @property
    @abstractmethod
    def id(self) -> int | None:
        ...

    @abstractmethod
    def validate(self) -> bool:
        ...


# ── Dataclass (para dados simples sem validação) ──
@dataclass
class AuditInfo:
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime | None = None
    created_by: str = "system"


# ── Classe concreta ──
class Product(BaseEntity):
    """Modelo de produto com validação de negócio."""

    # Atributo de classe (compartilhado entre instâncias)
    _max_name_length: int = 200

    def __init__(self, name: str, price: float, stock: int, id: int | None = None) -> None:
        # Atributos de instância
        self._id = id
        self._name = name
        self._price = price
        self._stock = stock
        self.audit = AuditInfo()

    # ── Property (getter/setter pythônico) ──
    @property
    def id(self) -> int | None:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if len(value) > self._max_name_length:
            raise ValueError(f"Nome excede {self._max_name_length} caracteres")
        self._name = value

    # ── Método de instância ──
    def validate(self) -> bool:
        return self._price > 0 and self._stock >= 0 and len(self._name) > 0

    def reduce_stock(self, quantity: int) -> None:
        if quantity > self._stock:
            raise ValueError("Estoque insuficiente")
        self._stock -= quantity

    # ── Class method (factory method) ──
    @classmethod
    def from_dict(cls, data: dict) -> "Product":
        return cls(name=data["name"], price=data["price"], stock=data["stock"])

    # ── Static method (utilitário sem acesso à instância) ──
    @staticmethod
    def format_price(price: float) -> str:
        return f"R$ {price:,.2f}"

    # ── Dunder methods ──
    def __str__(self) -> str:
        return f"{self.name} - {self.format_price(self._price)}"

    def __repr__(self) -> str:
        return f"Product(id={self._id}, name={self._name!r}, price={self._price}, stock={self._stock})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Product):
            return NotImplemented
        return self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)
```

### Exemplo: Protocol (Structural Subtyping)

```python
from typing import Protocol


class Repository(Protocol):
    """Qualquer classe que tenha esses métodos é um Repository — sem herança."""

    async def get(self, id: int) -> dict | None: ...
    async def save(self, entity: dict) -> dict: ...
    async def delete(self, id: int) -> bool: ...


# Esta classe satisfaz o Protocol sem declarar herança
class InMemoryRepository:
    def __init__(self) -> None:
        self._data: dict[int, dict] = {}

    async def get(self, id: int) -> dict | None:
        return self._data.get(id)

    async def save(self, entity: dict) -> dict:
        self._data[entity["id"]] = entity
        return entity

    async def delete(self, id: int) -> bool:
        return self._data.pop(id, None) is not None


# Funciona com type checking — InMemoryRepository satisfaz Repository
def get_service(repo: Repository) -> None:
    ...
```

---

## Módulo 04 — Async/Await em Python

**Objetivo:** Entender o event loop e programação assíncrona.

### Conteúdo

1. **Coroutines e event loop** — `asyncio`, como funciona por baixo
2. **`async def` e `await`** — quando usar, o que acontece se esquecer o `await`
3. **`asyncio.gather`** — execução concorrente de múltiplas coroutines
4. **`asyncio.TaskGroup`** — Python 3.11+, structured concurrency
5. **Sync vs Async** — impacto em I/O-bound vs CPU-bound, quando async faz diferença
6. **Armadilhas comuns** — blocking the event loop, mistura sync/async, `time.sleep()` vs `asyncio.sleep()`
7. **FastAPI e async** — como o framework lida com handlers sync e async (threadpool vs event loop)

### Exemplo: Concorrência com gather vs sequencial

```python
import asyncio
import time


async def buscar_usuario(user_id: int) -> dict:
    """Simula I/O — busca no banco."""
    await asyncio.sleep(1)  # 1 segundo de I/O
    return {"id": user_id, "name": f"User {user_id}"}


async def buscar_pedidos(user_id: int) -> list[dict]:
    """Simula I/O — busca no banco."""
    await asyncio.sleep(1)  # 1 segundo de I/O
    return [{"order_id": 1, "user_id": user_id, "total": 99.90}]


# ── SEQUENCIAL: 2 segundos ──
async def get_user_data_sequencial(user_id: int) -> dict:
    usuario = await buscar_usuario(user_id)      # 1s
    pedidos = await buscar_pedidos(user_id)       # 1s
    return {"usuario": usuario, "pedidos": pedidos}  # Total: ~2s


# ── CONCORRENTE: 1 segundo ──
async def get_user_data_concorrente(user_id: int) -> dict:
    usuario, pedidos = await asyncio.gather(
        buscar_usuario(user_id),    # ─┐
        buscar_pedidos(user_id),    # ─┤ Executam ao mesmo tempo
    )                                # ─┘
    return {"usuario": usuario, "pedidos": pedidos}  # Total: ~1s


# ── TaskGroup (Python 3.11+) — com tratamento de erros melhor ──
async def get_user_data_taskgroup(user_id: int) -> dict:
    async with asyncio.TaskGroup() as tg:
        task_usuario = tg.create_task(buscar_usuario(user_id))
        task_pedidos = tg.create_task(buscar_pedidos(user_id))
    return {"usuario": task_usuario.result(), "pedidos": task_pedidos.result()}
```

### Armadilha: Blocking the Event Loop

```python
import time

# ❌ ERRADO — bloqueia o event loop inteiro
async def handler_ruim():
    time.sleep(5)  # Bloqueia! Nenhuma outra request é atendida
    return {"status": "done"}

# ✅ CORRETO — libera o event loop
async def handler_bom():
    await asyncio.sleep(5)  # Non-blocking
    return {"status": "done"}

# ✅ CORRETO — se precisa chamar código sync bloqueante
async def handler_com_sync():
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, funcao_sync_pesada)
    return {"result": result}
```

---

## Módulo 05 — FastAPI: Construindo APIs REST Profissionais

**Objetivo:** Dominar o framework principal do curso.

### Conteúdo

1. **Por que FastAPI** — comparativo com Flask, Django REST Framework
2. **Rotas CRUD** — `GET`, `POST`, `PUT`, `DELETE`, `PATCH`
3. **Path params, query params, request body** — validação automática com Pydantic
4. **Response models e status codes** — `response_model`, `status_code`
5. **Validação automática com Pydantic v2** — validators, field constraints
6. **Dependency Injection nativa** — `Depends()`, sub-dependencies, scoped dependencies
7. **Middleware** — CORS, logging, timing, custom middleware
8. **Exception handlers customizados** — `@app.exception_handler`, HTTPException
9. **Routers e organização modular** — `APIRouter`, `include_router`, prefixes, tags
10. **Lifespan events** — startup/shutdown com `@asynccontextmanager`
11. **Background tasks** — `BackgroundTasks` para operações fire-and-forget
12. **OpenAPI/Swagger** — customização do schema, descriptions, examples

### Exemplo: Dependency Injection (Depends)

```python
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from order_api.infra.database import get_db
from order_api.repositories.product_repository import ProductRepository
from order_api.services.product_service import ProductService


# Cadeia de dependências:
# get_db() → ProductRepository(session) → ProductService(repo) → endpoint

async def get_product_repository(
    session: AsyncSession = Depends(get_db),
) -> ProductRepository:
    return ProductRepository(session)


async def get_product_service(
    repo: ProductRepository = Depends(get_product_repository),
) -> ProductService:
    return ProductService(repo)


app = FastAPI()

@app.get("/products/{product_id}")
async def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),  # DI automático!
):
    product = await service.get_by_id(product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produto não encontrado")
    return product
```

### Exemplo: Lifespan Events

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI

from order_api.config.logging import setup_logging
from order_api.config.settings import get_settings
from order_api.core.keyvault import load_secrets
from order_api.infra.database import init_db, close_db
from order_api.infra.redis import init_redis, close_redis


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── STARTUP ──
    settings = get_settings()
    setup_logging(settings)
    await load_secrets(settings)   # Busca segredos do Azure Key Vault
    await init_db(settings)        # Cria engines e pools de conexão
    await init_redis(settings)     # Conecta ao Redis

    yield  # App rodando — atende requests

    # ── SHUTDOWN ──
    await close_redis()
    await close_db()


app = FastAPI(
    title="Order API",
    version="0.1.0",
    lifespan=lifespan,
)
```

---

## Módulo 06 — Estrutura de Projeto Complexo

**Objetivo:** Definir a arquitetura de pastas profissional com explicação de cada elemento.

### Estrutura Completa (com descrição de cada pasta e arquivo)

```
order-api/
│
├── pyproject.toml              # Manifesto do projeto: nome, versão, dependências, scripts,
│                               # config de ferramentas (ruff, pytest).
│                               # Equivale a package.json + tsconfig.json combinados.
│
├── uv.lock                     # Lockfile gerado pelo UV. Garante builds reproduzíveis.
│                               # NUNCA editar manualmente. Gerado por `uv lock`.
│
├── Dockerfile                  # Build multi-stage com UV:
│                               #   Stage 1 (build): ghcr.io/astral-sh/uv:python3.12-bookworm
│                               #   Stage 2 (runtime): python:3.12-slim-bookworm
│                               # `uv sync --frozen --no-dev` instala apenas deps de produção.
│
├── docker-compose.yml          # Orquestra a stack completa:
│                               #   order-api (porta 8000), sqlserver (1433), oracle (1521),
│                               #   redis (6379), cloudbeaver (8978).
│                               # Define volumes, portas, networks, healthchecks, depends_on.
│
├── .env.example                # Template do .env com placeholders. Versionado no git.
│                               # Serve como documentação das variáveis necessárias.
│
├── .env                        # Credenciais REAIS do Azure SDK + senhas locais de containers.
│                               # NUNCA versionado (.gitignore + .dockerignore).
│
├── .dockerignore               # Exclui do build context: .env, .git, __pycache__, .venv, tests/
│
├── .gitignore                  # Exclui do git: .env, .venv, __pycache__, *.pyc, .mypy_cache/
│
├── README.md                   # Documentação: pré-requisitos, setup, como rodar, arquitetura, endpoints
│
├── alembic.ini                 # Config do Alembic (migrations).
│                               # Aponta para alembic/ e define connection string (via env var).
│
├── scripts/                    # ── SCRIPTS DE INICIALIZAÇÃO DOS BANCOS ──
│   │                           # Executados automaticamente no primeiro `docker compose up`.
│   │
│   ├── sqlserver/
│   │   └── init.sql            # Cria database ORDER_DB, schema order_api,
│   │                           # login/user order_api_user com permissões restritas ao schema.
│   │                           # Concede: ALTER, INSERT, UPDATE, DELETE, SELECT, EXECUTE.
│   │
│   └── oracle/
│       └── init.sql            # Cria tablespace ORDER_DATA, user/schema ORDER_API
│                               # (no Oracle, user = schema) com quota no tablespace.
│                               # Concede: CREATE SESSION, TABLE, SEQUENCE, VIEW.
│
├── alembic/                    # ── MIGRATIONS DE BANCO ──
│   ├── env.py                  # Conecta Alembic ao SQLAlchemy async engine.
│   │                           # Lê connection string do settings. Suporta async migrations.
│   └── versions/               # Arquivos de migration (um por alteração de schema).
│       └── 001_initial.py      # Migration inicial: cria tabelas users, products, orders, order_items.
│
│                               # ── DADOS PERSISTIDOS (fora do projeto) ──
│                               # Os bind mounts apontam para $env:APPDATA\order-api\:
│                               #   sqlserver/   → /var/opt/mssql/data
│                               #   oracle/      → /opt/oracle/oradata
│                               #   redis/       → /data
│                               #   cloudbeaver/ → /opt/cloudbeaver/workspace
│                               # Configurado via variável DATA_DIR no docker-compose.yml.
│                               # Dados NUNCA ficam dentro da árvore do projeto.
│
├── src/                        # ── CÓDIGO-FONTE ──
│   └── order_api/              # Pacote principal da aplicação.
│       │
│       ├── __init__.py         # Marca como pacote Python. Pode conter __version__.
│       │
│       ├── main.py             # ENTRY POINT: cria o app FastAPI.
│       │                       # - Registra routers (api/v1/router.py)
│       │                       # - Configura lifespan (startup: DB, Redis, KeyVault, logging / shutdown: cleanup)
│       │                       # - Adiciona middleware (CORS, timing)
│       │                       # - Define exception handlers globais
│       │
│       ├── config/             # ── CONFIGURAÇÃO CENTRALIZADA ──
│       │   ├── __init__.py
│       │   │
│       │   ├── settings.py     # Classe Settings herda de BaseSettings (pydantic-settings).
│       │   │                   # Carrega env vars e valida tipos automaticamente.
│       │   │                   # Agrupa configs por domínio:
│       │   │                   #   DatabaseSettings, RedisSettings, AzureSettings, AuthSettings
│       │   │                   # Suporta KeyVaultSettingsSource para carregar segredos do Azure.
│       │   │
│       │   └── logging.py      # Configuração do logging:
│       │                       # - configure_azure_monitor() com connection string
│       │                       # - Setup de structlog como frontend
│       │                       # - Logger com namespace para App Insights
│       │                       # - Cloud Role Name para Application Map
│       │
│       ├── api/                # ── CAMADA DE APRESENTAÇÃO (HTTP) ──
│       │   │                   # Responsabilidade: receber requests, validar input,
│       │   │                   # chamar services, retornar responses.
│       │   │                   # NÃO contém regras de negócio.
│       │   │
│       │   ├── __init__.py
│       │   │
│       │   ├── deps.py         # Dependencies COMPARTILHADAS entre routers:
│       │   │                   #   get_db() → AsyncSession
│       │   │                   #   get_current_user() → User (validação JWT)
│       │   │                   #   get_settings() → Settings
│       │   │                   #   require_role("admin") → dependency factory
│       │   │                   # Usadas via Depends() nos endpoints.
│       │   │
│       │   └── v1/             # VERSIONAMENTO da API.
│       │       │               # Permite criar v2 futura sem quebrar v1.
│       │       │
│       │       ├── __init__.py
│       │       │
│       │       ├── router.py   # Agrega TODOS os routers v1 em um único APIRouter.
│       │       │               # prefix="/api/v1", registra orders, products, auth.
│       │       │
│       │       ├── orders.py   # Endpoints de PEDIDOS:
│       │       │               #   GET    /api/v1/orders          → listar (paginado)
│       │       │               #   POST   /api/v1/orders          → criar pedido
│       │       │               #   GET    /api/v1/orders/{id}     → detalhe
│       │       │               #   PUT    /api/v1/orders/{id}     → atualizar
│       │       │               #   DELETE /api/v1/orders/{id}     → cancelar
│       │       │               #   PATCH  /api/v1/orders/{id}/status → mudar status
│       │       │
│       │       ├── products.py # Endpoints de PRODUTOS:
│       │       │               #   CRUD completo + busca paginada com filtros
│       │       │               #   Usa cache Redis para leituras frequentes
│       │       │
│       │       └── auth.py     # Endpoints de AUTENTICAÇÃO:
│       │                       #   POST /api/v1/auth/register  → registrar usuário
│       │                       #   POST /api/v1/auth/login     → gerar JWT
│       │                       #   POST /api/v1/auth/refresh   → renovar token
│       │
│       ├── core/               # ── COMPONENTES TRANSVERSAIS (cross-cutting concerns) ──
│       │   │                   # Funcionalidades usadas por múltiplas camadas.
│       │   │
│       │   ├── __init__.py
│       │   │
│       │   ├── security.py     # Segurança:
│       │   │                   #   create_access_token(), create_refresh_token()
│       │   │                   #   verify_token() → decode JWT
│       │   │                   #   hash_password(), verify_password() → passlib/bcrypt
│       │   │                   #   OAuth2PasswordBearer scheme
│       │   │
│       │   ├── cache.py        # Cache Redis:
│       │   │                   #   get_cached(key), set_cached(key, value, ttl)
│       │   │                   #   invalidate(key), invalidate_pattern(pattern)
│       │   │                   #   @cached(ttl=300) → decorator para services
│       │   │
│       │   └── keyvault.py     # Azure Key Vault:
│       │                       #   Inicialização async do SecretClient
│       │                       #   get_secret(name) com cache local
│       │                       #   KeyVaultSettingsSource para pydantic-settings
│       │                       #   load_secrets() chamado no lifespan startup
│       │
│       ├── domain/             # ── DOMÍNIO (modelos de dados) ──
│       │   │                   # Separação clara: Models (banco) vs Schemas (API).
│       │   │
│       │   ├── __init__.py
│       │   │
│       │   ├── models/         # Modelos ORM (SQLAlchemy) — REPRESENTAM TABELAS no banco.
│       │   │   │               # Usados APENAS pelos repositories e migrations.
│       │   │   │
│       │   │   ├── __init__.py
│       │   │   │
│       │   │   ├── base.py     # DeclarativeBase compartilhada.
│       │   │   │               # Mixins comuns: id (PK), created_at, updated_at.
│       │   │   │               # __table_args__ com schema configurável.
│       │   │   │
│       │   │   ├── order.py    # Modelo Order:
│       │   │   │               #   id, user_id (FK), status, total, created_at, updated_at
│       │   │   │               #   Relacionamento: Order → OrderItem (1:N), Order → User (N:1)
│       │   │   │
│       │   │   ├── product.py  # Modelo Product:
│       │   │   │               #   id, name, price, stock, category, is_active
│       │   │   │
│       │   │   └── user.py     # Modelo User:
│       │   │                   #   id, email (unique), hashed_password, role, is_active
│       │   │
│       │   └── schemas/        # Schemas Pydantic (request/response).
│       │       │               # NÃO são tabelas — são CONTRATOS da API.
│       │       │               # Definem o que o client envia e recebe.
│       │       │
│       │       ├── __init__.py
│       │       │
│       │       ├── order.py    # OrderCreate, OrderUpdate, OrderResponse, OrderListResponse
│       │       │
│       │       ├── product.py  # ProductCreate, ProductUpdate, ProductResponse
│       │       │               # PaginatedResponse[ProductResponse]
│       │       │
│       │       ├── user.py     # UserCreate, UserResponse, UserLogin
│       │       │
│       │       └── token.py    # TokenResponse (access + refresh), TokenPayload, RefreshTokenRequest
│       │
│       ├── services/           # ── CAMADA DE NEGÓCIO (regras e orquestração) ──
│       │   │                   # Responsabilidade: implementar regras de negócio,
│       │   │                   # orquestrar repositories e componentes core.
│       │   │                   # NÃO conhece HTTP (FastAPI, Request, Response).
│       │   │
│       │   ├── __init__.py
│       │   │
│       │   ├── order_service.py    # Regras de pedido:
│       │   │                       #   validar estoque, calcular total, mudar status.
│       │   │                       #   Usa: OrderRepository + ProductRepository.
│       │   │
│       │   ├── product_service.py  # Regras de produto:
│       │   │                       #   CRUD com invalidação/leitura de cache Redis.
│       │   │                       #   Usa: ProductRepository + cache helpers.
│       │   │
│       │   └── user_service.py     # Regras de usuário:
│       │                           #   Registro (hash senha), login (verificar senha + gerar JWT).
│       │                           #   Usa: UserRepository + security.
│       │
│       ├── repositories/       # ── CAMADA DE ACESSO A DADOS (abstração sobre ORM) ──
│       │   │                   # Responsabilidade: encapsular queries SQLAlchemy.
│       │   │                   # Services NUNCA acessam o banco diretamente.
│       │   │                   # Facilita: testes (mock), troca de datasource, reutilização.
│       │   │
│       │   ├── __init__.py
│       │   │
│       │   ├── base.py             # BaseRepository[T] — genérico async:
│       │   │                       #   get(id), get_all(skip, limit), create(entity),
│       │   │                       #   update(id, data), delete(id).
│       │   │                       #   Recebe AsyncSession via __init__.
│       │   │
│       │   ├── order_repository.py # Queries específicas de Order:
│       │   │                       #   get_by_user(user_id), get_by_status(status),
│       │   │                       #   get_with_items(order_id) — joins.
│       │   │
│       │   ├── product_repository.py # Queries específicas de Product:
│       │   │                         #   search_by_category(cat), search_by_price_range(min, max)
│       │   │
│       │   └── user_repository.py  # Queries específicas de User:
│       │                           #   get_by_email(email) — usado no login.
│       │
│       └── infra/              # ── INFRAESTRUTURA (conexões a serviços externos) ──
│           │                   # Responsabilidade: criar e gerenciar conexões.
│           │                   # Nenhuma lógica de negócio aqui.
│           │
│           ├── __init__.py
│           │
│           ├── database.py     # Engine async (create_async_engine) para SQL Server e Oracle.
│           │                   # async_sessionmaker para cada banco.
│           │                   # get_db() — dependency generator que fornece AsyncSession.
│           │                   # Suporte multi-database (SQL Server como primário, Oracle como secundário).
│           │
│           └── redis.py        # Redis connection pool async.
│                               # get_redis() — dependency generator.
│                               # Health check endpoint helper.
│
├── tests/                      # ── TESTES ──
│   │
│   ├── __init__.py
│   │
│   ├── conftest.py             # Fixtures COMPARTILHADAS:
│   │                           #   app de teste (FastAPI TestClient)
│   │                           #   client httpx (AsyncClient)
│   │                           #   db session com SQLite in-memory (para unit tests)
│   │                           #   mock Redis
│   │                           #   factory de usuários/produtos/pedidos para testes
│   │
│   ├── unit/                   # Testes UNITÁRIOS:
│   │   │                       # Isolam services e domain. Repositories são mockados.
│   │   │
│   │   ├── test_order_service.py
│   │   ├── test_product_service.py
│   │   └── test_security.py
│   │
│   └── integration/            # Testes de INTEGRAÇÃO:
│       │                       # Testam endpoints via httpx AsyncClient.
│       │                       # Usam DB real (test container) ou SQLite in-memory.
│       │
│       ├── test_orders_api.py
│       ├── test_products_api.py
│       └── test_auth_api.py
```

### Fluxo de Dependência entre Camadas

```
Request HTTP
    │
    ▼
┌─────────┐     Depends()     ┌───────────┐     __init__()     ┌──────────────┐     AsyncSession     ┌────────────┐
│  API     │ ───────────────▶ │  Service   │ ───────────────▶  │  Repository  │ ──────────────────▶  │   Infra    │
│ (router) │                  │ (regras)   │                   │ (queries)    │                      │ (database) │
└─────────┘                   └───────────┘                    └──────────────┘                      └────────────┘
    │                              │                                                                      │
    │                              ▼                                                                      │
    │                         ┌─────────┐                                                                 │
    │                         │  Core   │ ◀───────────────────────────────────────────────────────────────┘
    │                         │(security│   (cache, keyvault, security são usados por services e infra)
    │                         │ cache,  │
    │                         │keyvault)│
    │                         └─────────┘
    │
    ▼
┌──────────┐
│ Domain   │ ◀── Usado por TODAS as camadas:
│ (models, │     - models: repositories + migrations
│  schemas)│     - schemas: API (request/response) + services
└──────────┘
```

### Regras de Dependência

| Camada          | Pode depender de                              | NÃO pode depender de          |
|-----------------|----------------------------------------------|-------------------------------|
| `api/`          | `services/`, `domain/schemas/`, `core/`, `config/` | `repositories/`, `infra/` |
| `services/`     | `repositories/`, `domain/`, `core/`           | `api/`, `infra/`             |
| `repositories/` | `domain/models/`, `infra/`                    | `api/`, `services/`, `core/` |
| `core/`         | `config/`, libs externas                      | `api/`, `services/`, `repositories/` |
| `infra/`        | `config/`, libs externas                      | `api/`, `services/`, `domain/` |
| `domain/`       | Nenhuma camada interna (apenas libs: SQLAlchemy, Pydantic) | Tudo               |

---

## Módulo 07 — Acesso a Dados: Oracle e SQL Server

**Objetivo:** Conectar a bancos enterprise com SQLAlchemy async, usando schemas dedicados e CloudBeaver para visualização.

### Conteúdo

1. **SQLAlchemy 2.0** — ORM moderno com async support nativo
2. **Engine e Session assíncronos** — `create_async_engine`, `async_sessionmaker`
3. **Modelos ORM** — declarative base, `Mapped`, `mapped_column`
4. **Relacionamentos** — 1:N (`relationship`, `ForeignKey`), N:N (association table)
5. **Schemas de banco dedicados**:
   - **SQL Server**: database `ORDER_DB`, schema `order_api` (nunca usar `dbo`)
     - Tabelas: `order_api.orders`, `order_api.products`, `order_api.users`, `order_api.order_items`
     - Login/user dedicado `order_api_user` com permissões restritas ao schema
   - **Oracle**: user/schema `ORDER_API` (no Oracle, user = schema)
     - Tablespace dedicado `ORDER_DATA`
     - Tabelas: `ORDER_API.ORDERS`, `ORDER_API.PRODUCTS`, etc.
   - Scripts de inicialização executados automaticamente no `docker compose up`
   - Configuração no SQLAlchemy: `__table_args__ = {"schema": "order_api"}`
6. **Migrations com Alembic** (async) — respeitando o schema configurado
7. **Driver Oracle**: `oracledb` (sucessor do cx_Oracle) + `sqlalchemy[asyncio]`
8. **Driver SQL Server**: `aioodbc` via FreeTDS + `sqlalchemy[asyncio]`
9. **Connection pooling** — `pool_size`, `max_overflow`, `pool_recycle`, `pool_pre_ping`
10. **Repository pattern** — implementação genérica async com type hints
11. **Unit of Work** — async context manager para transações
12. **CloudBeaver** — UI web para consultar e visualizar dados:
    - Acessível em `http://localhost:8978`
    - Conexões pré-configuradas para SQL Server e Oracle
    - Workspace persistido em `$env:APPDATA\order-api\cloudbeaver\`
    - Navegação de schemas, execução de queries, visualização de relacionamentos

### Exemplo: Modelo ORM com Schema

```python
from datetime import datetime
from sqlalchemy import String, ForeignKey, Numeric
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "order_api"}  # ← Schema dedicado!

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(50), default="user")
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # Relacionamento 1:N — Um User tem muitos Orders
    orders: Mapped[list["Order"]] = relationship(back_populates="user", lazy="selectin")


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = {"schema": "order_api"}

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("order_api.users.id"))  # ← FK com schema!
    status: Mapped[str] = mapped_column(String(50), default="pending")
    total: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    user: Mapped["User"] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", lazy="selectin")
```

### Exemplo: Repository Genérico Async

```python
from typing import Generic, TypeVar, Type
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from order_api.domain.models.base import Base

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    def __init__(self, model: Type[T], session: AsyncSession) -> None:
        self._model = model
        self._session = session

    async def get(self, id: int) -> T | None:
        return await self._session.get(self._model, id)

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[T]:
        stmt = select(self._model).offset(skip).limit(limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, entity: T) -> T:
        self._session.add(entity)
        await self._session.flush()
        await self._session.refresh(entity)
        return entity

    async def update(self, entity: T) -> T:
        await self._session.flush()
        await self._session.refresh(entity)
        return entity

    async def delete(self, entity: T) -> None:
        await self._session.delete(entity)
        await self._session.flush()
```

### Exemplo: Script de Init — SQL Server

```sql
-- scripts/sqlserver/init.sql

-- Cria o database
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'ORDER_DB')
BEGIN
    CREATE DATABASE ORDER_DB;
END
GO

USE ORDER_DB;
GO

-- Cria o schema dedicado
IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = 'order_api')
BEGIN
    EXEC('CREATE SCHEMA order_api');
END
GO

-- Cria login e user com permissões restritas
IF NOT EXISTS (SELECT * FROM sys.server_principals WHERE name = 'order_api_user')
BEGIN
    CREATE LOGIN order_api_user WITH PASSWORD = '$(ORDER_API_DB_PASSWORD)';
END
GO

IF NOT EXISTS (SELECT * FROM sys.database_principals WHERE name = 'order_api_user')
BEGIN
    CREATE USER order_api_user FOR LOGIN order_api_user WITH DEFAULT_SCHEMA = order_api;
END
GO

-- Permissões apenas no schema order_api
GRANT ALTER, INSERT, UPDATE, DELETE, SELECT, EXECUTE ON SCHEMA::order_api TO order_api_user;
GO
```

### Exemplo: Script de Init — Oracle

```sql
-- scripts/oracle/init.sql

-- Cria tablespace dedicado
CREATE TABLESPACE order_data
    DATAFILE '/opt/oracle/oradata/ORDER_DATA01.dbf'
    SIZE 100M AUTOEXTEND ON NEXT 50M MAXSIZE 1G;

-- Cria user/schema (no Oracle, user = schema)
CREATE USER order_api IDENTIFIED BY "$(ORDER_API_DB_PASSWORD)"
    DEFAULT TABLESPACE order_data
    QUOTA UNLIMITED ON order_data;

-- Permissões mínimas
GRANT CREATE SESSION TO order_api;
GRANT CREATE TABLE TO order_api;
GRANT CREATE SEQUENCE TO order_api;
GRANT CREATE VIEW TO order_api;
GRANT CREATE PROCEDURE TO order_api;
```

---

## Módulo 08 — Azure Key Vault (Uso Real)

**Objetivo:** Gerenciar segredos de forma segura com integração real ao Azure Key Vault.

### Conteúdo

1. **O que é Azure Key Vault** — cofre de segredos na nuvem, quando usar
2. **Libs necessárias** — `azure-identity` + `azure-keyvault-secrets`
3. **Autenticação via `DefaultAzureCredential`**:
   - Em dev: credenciais do Service Principal no `.env` (`AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_CLIENT_SECRET`)
   - Em produção: Managed Identity (zero credenciais em arquivo)
4. **Client assíncrono** — `SecretClient` com transporte async
5. **Cache local de segredos** — evitar round-trips ao Azure em cada request
6. **Integração com `pydantic-settings`** — `KeyVaultSettingsSource` customizado carrega segredos no startup
7. **Fluxo completo**:

   ```
   App inicia → lê .env (creds SDK) → autentica no Azure → busca segredos do Key Vault → popula Settings
   ```

8. **Separação de responsabilidades do `.env`**:
   - `.env` armazena APENAS credenciais do Service Principal para o SDK
   - Segredos da aplicação (connection strings, API keys) vivem APENAS no Key Vault

### Exemplo: KeyVault Client Async

```python
from azure.identity.aio import DefaultAzureCredential
from azure.keyvault.secrets.aio import SecretClient


class KeyVaultManager:
    def __init__(self, vault_url: str) -> None:
        self._vault_url = vault_url
        self._credential = DefaultAzureCredential()
        self._client = SecretClient(vault_url=vault_url, credential=self._credential)
        self._cache: dict[str, str] = {}

    async def get_secret(self, name: str) -> str:
        if name in self._cache:
            return self._cache[name]

        secret = await self._client.get_secret(name)
        self._cache[name] = secret.value
        return secret.value

    async def close(self) -> None:
        await self._client.close()
        await self._credential.close()
```

---

## Módulo 09 — Logging Estruturado com Application Insights

**Objetivo:** Observabilidade profissional com telemetria centralizada no Azure.

### Conteúdo

1. **Por que logging estruturado** — comparativo com print/logging.info básico
2. **OpenTelemetry** — conceitos: traces, spans, metrics, logs
3. **`azure-monitor-opentelemetry`** — distro oficial Azure (instala tudo que precisa)
4. **`configure_azure_monitor()`** — DEVE ser chamado early, antes de importar libs instrumentadas
5. **Integração com `logging` padrão** — logger com namespace customizado
6. **Structured logging** — campos extras, correlação automática de request
7. **Custom attributes em spans** — para debugging e filtragem no App Insights
8. **Cloud Role Name** — identifica o serviço no Application Map (cenário multi-serviço)
9. **Auto-instrumentação FastAPI** — requests HTTP capturados automaticamente
10. **Auto-instrumentação de dependências** — SQL, Redis, HTTP outbound capturados automaticamente
11. **Custom metrics e eventos** — `logger.info("evento", extra={"custom_dimension": valor})`
12. **Sampling** — reduzir volume em aplicações de alto tráfego
13. **Connection string** — `APPLICATIONINSIGHTS_CONNECTION_STRING` (armazenada no Key Vault, lida no startup)
14. **Integração com `structlog`** — como frontend de logging (opcional, para melhor DX local)
15. **Consultas KQL** — como analisar logs no Azure Portal (Application Insights → Logs)

### Exemplo: Setup do Logging

```python
import logging
from azure.monitor.opentelemetry import configure_azure_monitor
from order_api.config.settings import Settings


def setup_logging(settings: Settings) -> None:
    """Configura logging estruturado com App Insights. Chamar ANTES de importar libs instrumentadas."""

    configure_azure_monitor(
        connection_string=settings.appinsights_connection_string,
        logger_name="order_api",
    )

    logger = logging.getLogger("order_api")
    logger.setLevel(logging.INFO)

    # Log estruturado com campos extras
    logger.info(
        "Application started",
        extra={
            "custom_dimensions": {
                "environment": settings.environment,
                "version": settings.app_version,
            }
        },
    )
```

### Exemplo: KQL no App Insights

```kql
// Requests com erro nos últimos 30 minutos
requests
| where timestamp > ago(30m)
| where success == false
| project timestamp, name, resultCode, duration, operation_Id
| order by timestamp desc

// Dependências lentas (SQL, Redis)
dependencies
| where timestamp > ago(1h)
| where duration > 1000  // mais de 1 segundo
| summarize avg(duration), count() by target, type
| order by avg_duration desc

// Logs customizados com dimensões
traces
| where customDimensions.environment == "production"
| where severityLevel >= 3  // Warning+
| project timestamp, message, customDimensions
| order by timestamp desc
```

---

## Módulo 10 — Autenticação e Autorização

**Objetivo:** Implementar segurança completa na API.

### Conteúdo

1. **Conceitos** — Authentication (quem é) vs Authorization (o que pode)
2. **OAuth2 Password Flow + Bearer Token (JWT)**
3. **`python-jose`** ou **`PyJWT`** — geração e validação de tokens
4. **`passlib`** — hashing de senhas com bcrypt
5. **FastAPI `OAuth2PasswordBearer`** + `Depends` — integração nativa
6. **RBAC simples** — Roles (`admin`, `user`) e permissions
7. **Protegendo rotas** — dependency factories: `require_role("admin")`
8. **Refresh tokens** — fluxo completo de renovação
9. **Integração com Azure AD / Entra ID** — cenário enterprise (menção)

### Exemplo: Fluxo de Autenticação

```python
from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(data: dict, secret_key: str, expires_minutes: int = 30) -> str:
    to_encode = data.copy()
    to_encode["exp"] = datetime.utcnow() + timedelta(minutes=expires_minutes)
    to_encode["type"] = "access"
    return jwt.encode(to_encode, secret_key, algorithm="HS256")


async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        if payload.get("type") != "access":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
        return payload
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)


def require_role(role: str):
    """Factory de dependency para RBAC."""
    async def _check_role(current_user: dict = Depends(get_current_user)) -> dict:
        if current_user.get("role") != role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permissão insuficiente")
        return current_user
    return _check_role


# Uso nos endpoints:
# @router.delete("/users/{id}", dependencies=[Depends(require_role("admin"))])
```

---

## Módulo 11 — Cache com Redis

**Objetivo:** Implementar cache para performance da API.

### Conteúdo

1. **Por que cache e quando usar** — latência, custo de query, dados que mudam pouco
2. **Redis conceitos** — strings, hashes, TTL, pub/sub
3. **`redis.asyncio`** — redis-py com suporte async nativo
4. **Connection pool assíncrono** — reutilização de conexões
5. **Cache-aside pattern** — lê do cache, se miss vai ao banco e popula cache
6. **Invalidação de cache** — time-based (TTL), event-based (write-through), pattern-based
7. **Decorator `@cached`** — cache transparente para métodos de service
8. **Health check do Redis** — endpoint `/health` verifica conectividade

### Exemplo: Cache-aside com Decorator

```python
import json
import functools
from redis.asyncio import Redis


def cached(ttl: int = 300, prefix: str = ""):
    """Decorator que implementa cache-aside pattern."""
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # Gera a chave do cache
            redis: Redis = kwargs.get("redis") or args[0]._redis
            key = f"{prefix or func.__qualname__}:{json.dumps(args[1:], default=str)}:{json.dumps(kwargs, default=str)}"

            # Tenta ler do cache
            cached_value = await redis.get(key)
            if cached_value:
                return json.loads(cached_value)

            # Cache miss → executa a função original
            result = await func(*args, **kwargs)

            # Popula o cache
            if result is not None:
                await redis.setex(key, ttl, json.dumps(result, default=str))

            return result
        return wrapper
    return decorator


# Uso no service:
class ProductService:
    def __init__(self, repo: ProductRepository, redis: Redis) -> None:
        self._repo = repo
        self._redis = redis

    @cached(ttl=300, prefix="product")
    async def get_by_id(self, product_id: int) -> dict | None:
        product = await self._repo.get(product_id)
        return product.to_dict() if product else None

    async def update(self, product_id: int, data: dict) -> dict:
        product = await self._repo.update(product_id, data)
        # Invalida o cache após update
        await self._redis.delete(f"product:({product_id},):{{}}")
        return product.to_dict()
```

---

## Módulo 12 — Frameworks e Libs do Ecossistema Python

**Objetivo:** Mapa de referência rápida do ecossistema para devs vindos de outras linguagens.

### Tabela de Referência

| Categoria          | Lib/Framework                      | O que resolve                                         | Equivalente C#/Java                |
|--------------------|------------------------------------|-------------------------------------------------------|-------------------------------------|
| API REST           | **FastAPI**                        | Framework async de alta performance                   | ASP.NET Minimal API / Spring Boot   |
| API REST           | **Flask**                          | Microframework simples, síncrono                      | Express.js (conceito)               |
| API REST           | **Django REST Framework**          | Full-stack + API, batteries-included                  | ASP.NET MVC + EF                    |
| ORM                | **SQLAlchemy 2.0**                 | ORM + Core SQL, async support                         | Entity Framework Core / Hibernate   |
| ORM                | **Tortoise ORM**                   | ORM async-first, inspirado no Django                  | —                                   |
| Migrations         | **Alembic**                        | Versionamento de schema de banco                      | EF Migrations / Flyway              |
| Validação          | **Pydantic v2**                    | Validação e serialização de dados                     | FluentValidation / Bean Validation  |
| Settings           | **pydantic-settings**              | Configuração tipada (env vars, .env, secrets)         | IConfiguration / Spring Config      |
| Auth               | **python-jose** / **PyJWT**        | Geração e validação de JWT                            | System.IdentityModel.Tokens.Jwt     |
| Auth               | **passlib**                        | Hashing de senhas (bcrypt, argon2)                    | BCrypt.Net / Spring Security        |
| HTTP Client        | **httpx**                          | Client HTTP async (substituto do requests)            | HttpClient / OkHttp                 |
| Cache              | **redis-py**                       | Client Redis com suporte async                        | StackExchange.Redis / Jedis         |
| Task Queue         | **Celery** / **ARQ**               | Execução de tarefas em background                     | Hangfire / Spring Batch             |
| Testes             | **pytest**                         | Framework de testes (padrão de mercado)               | xUnit / NUnit / JUnit               |
| Testes             | **pytest-asyncio**                 | Suporte a testes async no pytest                      | —                                   |
| Testes             | **httpx + pytest**                 | Testes de integração de APIs                          | WebApplicationFactory               |
| Mocking            | **unittest.mock** / **pytest-mock**| Mocking e patching                                    | Moq / NSubstitute / Mockito         |
| Linting            | **Ruff**                           | Linter + formatter ultrarrápido (substitui flake8+black+isort) | SonarQube / Checkstyle     |
| Type Check         | **mypy** / **pyright**             | Verificação estática de tipos                         | Compilador C# / Java                |
| Logging            | **structlog** / **loguru**         | Logging estruturado                                   | Serilog / SLF4J                     |
| Observability      | **azure-monitor-opentelemetry**    | Distro OpenTelemetry → App Insights                   | Application Insights SDK            |
| Container          | **Docker**                         | Containerização                                       | Docker                              |
| Package Mgr        | **UV**                             | Gerenciador de pacotes/projetos moderno               | NuGet / Maven + Gradle              |
| Cloud              | **azure-identity**                 | Autenticação Azure (DefaultAzureCredential)           | Azure.Identity                      |
| Cloud              | **azure-keyvault-secrets**         | Acesso ao Key Vault                                   | Azure.Security.KeyVault.Secrets     |
| DB Driver          | **oracledb**                       | Driver Oracle async                                   | Oracle.ManagedDataAccess / ojdbc    |
| DB Driver          | **aioodbc**                        | Driver ODBC async (SQL Server)                        | Microsoft.Data.SqlClient / mssql-jdbc|
| DB UI              | **CloudBeaver**                    | UI web para consultar/visualizar bancos               | SSMS / SQL Developer / DBeaver      |

---

## Módulo 13 — Projeto Completo: Order API (Containerizado)

**Objetivo:** Consolidar TODOS os módulos anteriores em um projeto funcional, containerizado e pronto para executar.

### Escopo do Projeto

- API de gerenciamento de pedidos (Orders, Products, Users)
- CRUD completo com validação (Pydantic v2)
- Autenticação JWT (login, register, refresh)
- Autorização baseada em roles (admin, user) — RBAC
- Acesso a SQL Server via SQLAlchemy async (datasource primário)
- Acesso a Oracle via SQLAlchemy async (datasource secundário)
- Schemas dedicados: `order_api` (SQL Server) e `ORDER_API` (Oracle)
- Cache de produtos com Redis (cache-aside pattern)
- Segredos reais via Azure Key Vault (credenciais SDK no `.env`)
- Logging estruturado com App Insights (OpenTelemetry distro)
- Migrations com Alembic (async)
- Testes unitários e de integração
- Containerização completa com Docker Compose (5 serviços)
- Dados persistidos via bind mount (SQL Server, Oracle, Redis, CloudBeaver)
- CloudBeaver para consulta e visualização dos bancos via browser

### Docker Compose Stack

| Serviço       | Imagem                              | Porta | Bind Mount                   | Propósito                          |
|---------------|-------------------------------------|-------|------------------------------|------------------------------------|
| `order-api`   | Build local (multi-stage UV)        | 8000  | `./.env:/app/.env:ro`        | API FastAPI                        |
| `sqlserver`   | `mcr.microsoft.com/mssql/server:2022-latest` | 1433  | `${DATA_DIR}/sqlserver/`, `./scripts/sqlserver/` | SQL Server 2022, schema `order_api` |
| `oracle`      | `gvenzl/oracle-xe:21-slim`          | 1521  | `${DATA_DIR}/oracle/`, `./scripts/oracle/` | Oracle XE 21c, schema `ORDER_API`   |
| `redis`       | `redis:7-alpine`                    | 6379  | `${DATA_DIR}/redis/`         | Redis 7 para cache                 |
| `cloudbeaver` | `dbeaver/cloudbeaver:latest`        | 8978  | `${DATA_DIR}/cloudbeaver/`   | UI web para consultar bancos       |

### Scripts de Inicialização de Schema

**SQL Server** (`scripts/sqlserver/init.sql`):

- Cria database `ORDER_DB`
- Cria schema `order_api` dentro de `ORDER_DB`
- Cria login `order_api_user` e user mapeado com `DEFAULT_SCHEMA = order_api`
- Concede `ALTER`, `INSERT`, `UPDATE`, `DELETE`, `SELECT`, `EXECUTE` apenas no schema `order_api`

**Oracle** (`scripts/oracle/init.sql`):

- Cria tablespace `ORDER_DATA`
- Cria user `ORDER_API` (user = schema no Oracle) com quota no tablespace
- Concede `CREATE SESSION`, `CREATE TABLE`, `CREATE SEQUENCE`, `CREATE VIEW`, `CREATE PROCEDURE`

### Bind Mounts Completos

| Volume Local                       | Container Path                     | Propósito                              |
|------------------------------------|------------------------------------|-----------------------------------------|
| `${DATA_DIR}/sqlserver/`           | `/var/opt/mssql/data`              | Dados SQL Server persistidos (mdf/ldf) |
| `${DATA_DIR}/oracle/`              | `/opt/oracle/oradata`              | Dados Oracle persistidos (datafiles)   |
| `${DATA_DIR}/redis/`               | `/data`                            | Dados Redis persistidos (RDB/AOF)      |
| `${DATA_DIR}/cloudbeaver/`         | `/opt/cloudbeaver/workspace`       | Configs e conexões do CloudBeaver      |
| `./scripts/sqlserver/`             | Init entrypoint do SQL Server      | Script de criação de schema            |
| `./scripts/oracle/`                | Init entrypoint do Oracle          | Script de criação de schema            |
| `./.env`                           | `/app/.env:ro`                     | Credenciais Azure SDK (read-only)      |

> **`DATA_DIR`** é definido no `.env` como `DATA_DIR=${APPDATA}/order-api` (resolvido pelo PowerShell).
> No `docker-compose.yml`, os volumes usam `${DATA_DIR}` para montar os dados.
> Em PowerShell, `$env:APPDATA` resolve para `C:\Users\<user>\AppData\Roaming`.

### `.env` — Conteúdo e Propósito

```env
# === Credenciais do Service Principal para o Azure SDK ===
# Usadas pelo DefaultAzureCredential para autenticar no Azure
AZURE_CLIENT_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
AZURE_TENANT_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
AZURE_CLIENT_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
AZURE_KEYVAULT_URL=https://meu-vault.vault.azure.net/

# === Application Insights ===
APPLICATIONINSIGHTS_CONNECTION_STRING=InstrumentationKey=xxx;IngestionEndpoint=https://...

# === Diretório de dados persistidos (bind mounts) ===
# Resolvido pelo PowerShell: $env:APPDATA resolve para C:\Users\<user>\AppData\Roaming
DATA_DIR=${APPDATA}/order-api

# === Config local do Docker Compose (senhas dos containers) ===
SQLSERVER_SA_PASSWORD=YourStr0ng!Pass
ORACLE_PASSWORD=YourStr0ng!Pass
REDIS_PASSWORD=redis123

# === Senha do user da aplicação nos bancos (usada pelos init scripts) ===
ORDER_API_DB_PASSWORD=OrderApi!Str0ng
```

**Fluxo em desenvolvimento:**

1. Docker Compose lê `.env` para configurar containers (SA_PASSWORD, ORACLE_PASSWORD, etc.)
2. Init scripts criam schemas e users nos bancos
3. API inicia, lê `.env` (creds do Service Principal)
4. SDK autentica no Azure via `DefaultAzureCredential`
5. API busca segredos reais (connection strings, JWT secret, etc.) do Key Vault
6. API está pronta para receber requests

**Fluxo em produção:**

- Managed Identity substitui as creds do `.env`
- Connection strings e secrets vêm do Key Vault
- Nenhum `.env` necessário

### Dockerfile (Multi-stage com UV)

```dockerfile
# ══════════════════════════════════════════════════════════
# Stage 1: BUILD — instala dependências com UV
# ══════════════════════════════════════════════════════════
FROM ghcr.io/astral-sh/uv:python3.12-bookworm AS builder

WORKDIR /app

# Copia apenas arquivos de dependência (cache layer)
COPY pyproject.toml uv.lock ./

# Instala dependências de produção (sem dev)
RUN uv sync --frozen --no-dev --no-install-project

# Copia código-fonte
COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini ./

# Instala o projeto
RUN uv sync --frozen --no-dev

# ══════════════════════════════════════════════════════════
# Stage 2: RUNTIME — imagem slim para produção
# ══════════════════════════════════════════════════════════
FROM python:3.12-slim-bookworm

# Dependências de sistema para drivers de banco
RUN apt-get update && apt-get install -y --no-install-recommends \
    unixodbc \
    freetds-dev \
    libaio1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copia venv do builder
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/src /app/src
COPY --from=builder /app/alembic /app/alembic
COPY --from=builder /app/alembic.ini /app/alembic.ini

# Configura PATH para usar o venv
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import httpx; r = httpx.get('http://localhost:8000/health'); r.raise_for_status()"

CMD ["uvicorn", "order_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Estrutura Completa do Curso (Workspace)

```
CursoPython/
│
├── PLANO.md                        # ← ESTE ARQUIVO (plano completo do curso)
│
├── docs/                           # Material didático por módulo
│   ├── modulo-01-essencial.md
│   ├── modulo-02-uv.md
│   ├── modulo-03-classes.md
│   ├── modulo-04-async.md
│   ├── modulo-05-fastapi.md
│   ├── modulo-06-estrutura.md
│   ├── modulo-07-dados.md
│   ├── modulo-08-keyvault.md
│   ├── modulo-09-logging-appinsights.md
│   ├── modulo-10-auth.md
│   ├── modulo-11-cache.md
│   └── modulo-12-libs.md
│
├── exemplos/                       # Snippets isolados por módulo
│   ├── modulo-01/
│   ├── modulo-02/
│   ├── modulo-03/
│   ├── modulo-04/
│   ├── modulo-05/
│   ├── modulo-06/
│   ├── modulo-07/
│   ├── modulo-08/
│   ├── modulo-09/
│   ├── modulo-10/
│   └── modulo-11/
│
└── order-api/                      # Projeto completo (Módulo 13)
    ├── pyproject.toml
    ├── uv.lock
    ├── Dockerfile
    ├── docker-compose.yml
    ├── .env.example
    ├── .dockerignore
    ├── .gitignore
    ├── README.md
    ├── alembic.ini
    ├── scripts/
    │   ├── sqlserver/init.sql
    │   └── oracle/init.sql
    ├── alembic/
    │   ├── env.py
    │   └── versions/
    ├── src/order_api/
    │   ├── __init__.py
    │   ├── main.py
    │   ├── config/
    │   │   ├── __init__.py
    │   │   ├── settings.py
    │   │   └── logging.py
    │   ├── api/
    │   │   ├── __init__.py
    │   │   ├── deps.py
    │   │   └── v1/
    │   │       ├── __init__.py
    │   │       ├── router.py
    │   │       ├── orders.py
    │   │       ├── products.py
    │   │       └── auth.py
    │   ├── core/
    │   │   ├── __init__.py
    │   │   ├── security.py
    │   │   ├── cache.py
    │   │   └── keyvault.py
    │   ├── domain/
    │   │   ├── __init__.py
    │   │   ├── models/
    │   │   │   ├── __init__.py
    │   │   │   ├── base.py
    │   │   │   ├── order.py
    │   │   │   ├── product.py
    │   │   │   └── user.py
    │   │   └── schemas/
    │   │       ├── __init__.py
    │   │       ├── order.py
    │   │       ├── product.py
    │   │       ├── user.py
    │   │       └── token.py
    │   ├── services/
    │   │   ├── __init__.py
    │   │   ├── order_service.py
    │   │   ├── product_service.py
    │   │   └── user_service.py
    │   ├── repositories/
    │   │   ├── __init__.py
    │   │   ├── base.py
    │   │   ├── order_repository.py
    │   │   ├── product_repository.py
    │   │   └── user_repository.py
    │   └── infra/
    │       ├── __init__.py
    │       ├── database.py
    │       └── redis.py
    └── tests/
        ├── __init__.py
        ├── conftest.py
        ├── unit/
        │   ├── test_order_service.py
        │   ├── test_product_service.py
        │   └── test_security.py
        └── integration/
            ├── test_orders_api.py
            ├── test_products_api.py
            └── test_auth_api.py
```

---

## Checklist de Verificação

Após implementar o projeto completo, verificar:

- [ ] `uv sync` no `order-api/` instala todas as dependências sem erros
- [ ] `docker compose up --build` sobe a stack completa (API + SQL Server + Oracle + Redis + CloudBeaver)
- [ ] Swagger UI acessível em `http://localhost:8000/docs`
- [ ] CloudBeaver acessível em `http://localhost:8978` com conexões para ambos os bancos
- [ ] Schemas criados automaticamente: `order_api` (SQL Server) e `ORDER_API` (Oracle)
- [ ] Endpoint `/health` retorna 200 com status de cada serviço (DB, Redis, Key Vault)
- [ ] Fluxo end-to-end: register → login → token → CRUD orders (com cache hit/miss)
- [ ] Tabelas visíveis no CloudBeaver dentro dos schemas corretos (não em `dbo` ou `SYS`)
- [ ] Logs estruturados visíveis no console e no Azure Portal (Application Insights → Logs)
- [ ] Dados persistem após `docker compose down` e `docker compose up`
- [ ] `uv run pytest` executa testes unitários e de integração
- [ ] `uv run ruff check .` sem erros de linting
- [ ] `.env` NÃO está dentro da imagem Docker (verificar com `docker history`)

---

## Decisões Técnicas

| Decisão                          | Justificativa                                                                 |
|----------------------------------|-------------------------------------------------------------------------------|
| **UV exclusivo**                 | Nenhum uso de pip/poetry/pipenv. UV é mais rápido e moderno                   |
| **SQLAlchemy 2.0 async**        | ORM único, drivers nativos async, API moderna com type hints                  |
| **Pydantic v2**                  | Schemas de request/response e settings — até 50x mais rápido que v1          |
| **Repository Pattern**          | Abstração sobre SQLAlchemy — facilita testes e troca de datasource            |
| **JWT local**                    | Implementado do zero para fins didáticos (sem IDP externo no projeto base)   |
| **Docker Compose**              | Stack auto-contida para dev local — zero dependência de infra externa         |
| **Bind mount do .env**          | Segurança — dados sensíveis nunca entram no build da imagem                   |
| **Bind mount de dados**         | `$env:APPDATA\order-api\` — dados fora do projeto, via `DATA_DIR` no `.env` |
| **Azure Key Vault real**        | `.env` contém APENAS creds do Service Principal; segredos da app no Vault    |
| **App Insights real**           | `azure-monitor-opentelemetry` como distro OpenTelemetry, connection string no Key Vault |
| **Schemas dedicados**           | `order_api` (SQL Server) e `ORDER_API` (Oracle) — nunca usar `dbo`/`SYS`    |
| **CloudBeaver**                 | UI web para consulta/visualização dos bancos — substitui SSMS/SQL Developer  |
| **Scripts de init automáticos** | Schemas, users e permissões criados no primeiro `docker compose up`          |

---

## Pré-requisitos do Aluno

### Obrigatórios

- **Windows 11** com **PowerShell 7+** (terminal padrão do curso)
- Docker Desktop instalado e rodando
- Python 3.12+ instalado
- UV instalado (`winget install astral-sh.uv`)
- Git instalado
- VS Code (recomendado) com extensões Python e Docker

### Para módulos Azure (08 e 09)

- Subscription Azure ativa
- Azure Key Vault provisionado com segredos do projeto
- Azure Application Insights provisionado
- Service Principal criado com acesso ao Key Vault
- Azure CLI instalado (`az login` para teste local)

> O curso incluirá instruções de provisionamento dos recursos Azure necessários.

---

## Convenções de Código

- **Formatter/Linter**: Ruff (substitui black + isort + flake8)
- **Line length**: 120 caracteres
- **Type hints**: obrigatórios em parâmetros e retorno de funções públicas
- **Docstrings**: apenas em classes e funções públicas (Google style)
- **Naming**: `snake_case` para funções/variáveis, `PascalCase` para classes, `UPPER_CASE` para constantes
- **Imports**: agrupados (stdlib → third-party → local), ordenados por Ruff
- **Testes**: prefixo `test_`, fixtures no `conftest.py`, `pytest.mark.asyncio` automático

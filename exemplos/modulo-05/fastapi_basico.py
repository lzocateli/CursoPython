"""
Módulo 05 — FastAPI Básico Completo
====================================
Demonstra: CRUD, Pydantic models, Depends() (DI), exception handler,
lifespan events e middleware. Armazenamento em memória (sem banco).
Para devs C#/Java: FastAPI = ASP.NET Minimal API + Swagger automático.

Executar: uvicorn fastapi_basico:app --reload
Docs:     http://localhost:8000/docs
"""

import time
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# =============================================================================
# Pydantic Models (equivalente a DTOs/ViewModels com validação automática)
# =============================================================================


class ProductCreate(BaseModel):
    """Request body para criação — sem id (gerado pelo servidor)."""

    name: str = Field(min_length=1, max_length=100, examples=["Notebook"])
    price: float = Field(gt=0, examples=[4999.90])


class ProductUpdate(BaseModel):
    """Request body para atualização parcial."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    price: float | None = Field(default=None, gt=0)


class ProductResponse(BaseModel):
    """Response — inclui campos gerados pelo servidor."""

    id: UUID
    name: str
    price: float
    created_at: datetime


# =============================================================================
# Repository (camada de dados — em memória para simplicidade)
# =============================================================================


class ProductRepository:
    """Repositório in-memory — em produção seria SQLAlchemy/asyncpg."""

    def __init__(self) -> None:
        self._storage: dict[UUID, ProductResponse] = {}

    def list_all(self) -> list[ProductResponse]:
        return list(self._storage.values())

    def get_by_id(self, id: UUID) -> ProductResponse | None:
        return self._storage.get(id)

    def create(self, data: ProductCreate) -> ProductResponse:
        product = ProductResponse(
            id=uuid4(), name=data.name, price=data.price, created_at=datetime.now()
        )
        self._storage[product.id] = product
        return product

    def update(self, id: UUID, data: ProductUpdate) -> ProductResponse | None:
        existing = self._storage.get(id)
        if not existing:
            return None
        updated = existing.model_copy(
            update={k: v for k, v in data.model_dump().items() if v is not None}
        )
        self._storage[id] = updated
        return updated

    def delete(self, id: UUID) -> bool:
        return self._storage.pop(id, None) is not None


# =============================================================================
# Service (regras de negócio — orquestra o repository)
# =============================================================================


class ProductService:
    def __init__(self, repo: ProductRepository) -> None:
        self.repo = repo

    def get_or_raise(self, id: UUID) -> ProductResponse:
        product = self.repo.get_by_id(id)
        if not product:
            raise HTTPException(status_code=404, detail=f"Produto {id} não encontrado")
        return product


# =============================================================================
# Dependency Injection (equivalente a services.AddScoped<T> no ASP.NET)
# =============================================================================

# Instância singleton — em produção viria do container de DI
_repo = ProductRepository()


def get_repository() -> ProductRepository:
    return _repo


def get_service(
    repo: Annotated[ProductRepository, Depends(get_repository)],
) -> ProductService:
    """Cadeia de dependências: endpoint → service → repository."""
    return ProductService(repo)


# Alias para type hint mais limpo nos endpoints
ServiceDep = Annotated[ProductService, Depends(get_service)]
RepoDep = Annotated[ProductRepository, Depends(get_repository)]


# =============================================================================
# Lifespan (equivalente a IHostedService / startup-shutdown em ASP.NET)
# =============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Código de inicialização e encerramento da aplicação."""
    print("🚀 Aplicação iniciando — seed de dados de exemplo")
    _repo.create(ProductCreate(name="Notebook", price=4999.90))
    _repo.create(ProductCreate(name="Mouse", price=89.90))
    yield  # aplicação rodando
    print("🛑 Aplicação encerrando — limpeza de recursos")


# =============================================================================
# App FastAPI
# =============================================================================

app = FastAPI(
    title="Order API — Exemplo Curso Python",
    version="1.0.0",
    lifespan=lifespan,
)

# --- Middleware CORS (equivalente a UseCors() no ASP.NET) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Middleware de timing (cross-cutting concern) ---
@app.middleware("http")
async def timing_middleware(request: Request, call_next) -> Response:
    inicio = time.perf_counter()
    response = await call_next(request)
    duracao = time.perf_counter() - inicio
    response.headers["X-Process-Time"] = f"{duracao:.4f}"
    return response


# --- Exception handler global ---
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return Response(
        content=f'{{"detail": "{exc}"}}',
        status_code=422,
        media_type="application/json",
    )


# =============================================================================
# Endpoints CRUD
# =============================================================================


@app.get("/products", response_model=list[ProductResponse])
def list_products(repo: RepoDep):
    """Lista todos os produtos."""
    return repo.list_all()


@app.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: UUID, service: ServiceDep):
    """Busca produto por ID — retorna 404 se não encontrado."""
    return service.get_or_raise(product_id)


@app.post("/products", response_model=ProductResponse, status_code=201)
def create_product(data: ProductCreate, repo: RepoDep):
    """Cria um novo produto."""
    return repo.create(data)


@app.patch("/products/{product_id}", response_model=ProductResponse)
def update_product(product_id: UUID, data: ProductUpdate, service: ServiceDep):
    """Atualização parcial — só altera campos enviados."""
    service.get_or_raise(product_id)  # garante que existe
    return service.repo.update(product_id, data)


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: UUID, service: ServiceDep):
    """Remove produto — retorna 404 se não encontrado."""
    service.get_or_raise(product_id)
    service.repo.delete(product_id)

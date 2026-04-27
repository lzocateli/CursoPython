"""
Módulo 06 — Arquitetura em Camadas (Layered Architecture)
=========================================================
Demonstra o padrão camada por camada: Domain → Repository → Service → API.
Fluxo de dependência: Endpoint → Service → Repository → Domain.
Para devs C#/Java: mesmo padrão de Controller → Service → Repository,
mas com Depends() do FastAPI ao invés de constructor injection.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

# =============================================================================
# CAMADA 1: Domain (Modelos e Schemas)
# =============================================================================
# Equivalente a Entities + DTOs em C#/Java


@dataclass
class Order:
    """Modelo de domínio — representa a entidade no "banco"."""

    customer_name: str
    total: float
    id: UUID = field(default_factory=uuid4)
    status: str = "pendente"
    created_at: datetime = field(default_factory=datetime.now)


class OrderCreate(BaseModel):
    """Schema de entrada — validação via Pydantic (como FluentValidation)."""

    customer_name: str = Field(min_length=2, max_length=100)
    total: float = Field(gt=0)


class OrderResponse(BaseModel):
    """Schema de saída — controla o que é exposto na API."""

    id: UUID
    customer_name: str
    total: float
    status: str
    created_at: datetime

    @classmethod
    def from_domain(cls, order: Order) -> "OrderResponse":
        """Factory: converte modelo de domínio → schema de resposta."""
        return cls(
            id=order.id,
            customer_name=order.customer_name,
            total=order.total,
            status=order.status,
            created_at=order.created_at,
        )


# =============================================================================
# CAMADA 2: Repository (Acesso a Dados)
# =============================================================================
# Equivalente a IRepository<T> + implementação com EF/Hibernate


class OrderRepository:
    """Repositório in-memory — em produção usaria SQLAlchemy async."""

    def __init__(self) -> None:
        self._db: dict[UUID, Order] = {}

    def save(self, order: Order) -> Order:
        self._db[order.id] = order
        return order

    def find_by_id(self, id: UUID) -> Order | None:
        return self._db.get(id)

    def find_all(self) -> list[Order]:
        return list(self._db.values())

    def update_status(self, id: UUID, status: str) -> Order | None:
        order = self._db.get(id)
        if order:
            order.status = status
        return order


# =============================================================================
# CAMADA 3: Service (Regras de Negócio)
# =============================================================================
# Equivalente a Application Service — orquestra repositórios e regras


class OrderService:
    """Serviço com regras de negócio — não conhece HTTP."""

    VALID_TRANSITIONS = {
        "pendente": ["confirmado", "cancelado"],
        "confirmado": ["enviado", "cancelado"],
        "enviado": ["entregue"],
    }

    def __init__(self, repo: OrderRepository) -> None:
        self.repo = repo

    def create_order(self, data: OrderCreate) -> Order:
        order = Order(customer_name=data.customer_name, total=data.total)
        return self.repo.save(order)

    def get_order(self, id: UUID) -> Order:
        order = self.repo.find_by_id(id)
        if not order:
            raise ValueError(f"Pedido {id} não encontrado")
        return order

    def advance_status(self, id: UUID, new_status: str) -> Order:
        """Regra de negócio: valida transição de status (state machine)."""
        order = self.get_order(id)
        allowed = self.VALID_TRANSITIONS.get(order.status, [])
        if new_status not in allowed:
            raise ValueError(
                f"Transição inválida: {order.status} → {new_status}. "
                f"Permitidas: {allowed}"
            )
        order.status = new_status
        return order


# =============================================================================
# CAMADA 4: API (Endpoints — a "casca" HTTP)
# =============================================================================
# Equivalente a Controllers no ASP.NET / Spring Boot

# --- Dependency Injection via Depends() ---

_repo = OrderRepository()  # singleton (em produção: scoped via lifespan)


def get_repo() -> OrderRepository:
    return _repo


def get_service(repo: Annotated[OrderRepository, Depends(get_repo)]) -> OrderService:
    return OrderService(repo)


ServiceDep = Annotated[OrderService, Depends(get_service)]

# --- App ---

app = FastAPI(title="Exemplo — Arquitetura em Camadas")


@app.post("/orders", response_model=OrderResponse, status_code=201)
def create_order(data: OrderCreate, service: ServiceDep):
    order = service.create_order(data)
    return OrderResponse.from_domain(order)


@app.get("/orders", response_model=list[OrderResponse])
def list_orders(service: ServiceDep):
    return [OrderResponse.from_domain(o) for o in service.repo.find_all()]


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: UUID, service: ServiceDep):
    try:
        order = service.get_order(order_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return OrderResponse.from_domain(order)


@app.patch("/orders/{order_id}/status")
def update_status(order_id: UUID, status: str, service: ServiceDep):
    """Avança o status do pedido respeitando a máquina de estados."""
    try:
        order = service.advance_status(order_id, status)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return OrderResponse.from_domain(order)

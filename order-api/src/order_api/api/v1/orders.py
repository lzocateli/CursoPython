"""Endpoints de pedidos — CRUD com validação de estoque."""

from fastapi import APIRouter, Depends, HTTPException, Query, status

from order_api.api.deps import get_current_user, get_order_service, require_role
from order_api.domain.schemas.order import (
    OrderCreate,
    OrderResponse,
    OrderUpdate,
    PaginatedOrderResponse,
)
from order_api.services.order_service import OrderService

router = APIRouter()


@router.get("", response_model=PaginatedOrderResponse)
async def list_orders(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    service: OrderService = Depends(get_order_service),
    current_user: dict = Depends(get_current_user),
):
    """Lista pedidos do usuário atual (admin vê todos)."""
    if current_user.get("role") == "admin":
        orders, total = await service.get_all(skip=skip, limit=limit)
    else:
        user_id = int(current_user["sub"])
        orders = await service.get_by_user(user_id, skip=skip, limit=limit)
        total = len(orders)

    return PaginatedOrderResponse(items=orders, total=total, skip=skip, limit=limit)


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    data: OrderCreate,
    service: OrderService = Depends(get_order_service),
    current_user: dict = Depends(get_current_user),
):
    """Cria um novo pedido para o usuário autenticado."""
    user_id = int(current_user["sub"])
    return await service.create(user_id, data)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    service: OrderService = Depends(get_order_service),
    current_user: dict = Depends(get_current_user),
):
    """Busca pedido por ID."""
    order = await service.get_by_id(order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Pedido não encontrado"
        )

    # Usuário comum só vê seus próprios pedidos
    if current_user.get("role") != "admin" and order.user_id != int(
        current_user["sub"]
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado"
        )

    return order


@router.patch("/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: int,
    data: OrderUpdate,
    service: OrderService = Depends(get_order_service),
    _: dict = Depends(require_role("admin")),
):
    """Atualiza status do pedido (admin only)."""
    if not data.status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Status é obrigatório"
        )
    return await service.update_status(order_id, data.status)


@router.delete("/{order_id}", response_model=OrderResponse)
async def cancel_order(
    order_id: int,
    service: OrderService = Depends(get_order_service),
    current_user: dict = Depends(get_current_user),
):
    """Cancela um pedido (devolve estoque)."""
    order = await service.get_by_id(order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Pedido não encontrado"
        )

    if current_user.get("role") != "admin" and order.user_id != int(
        current_user["sub"]
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado"
        )

    return await service.cancel(order_id)

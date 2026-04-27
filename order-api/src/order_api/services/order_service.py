"""Service — Order (regras de negócio de pedidos)."""

import logging

from fastapi import HTTPException, status

from order_api.domain.models.order import Order, OrderItem
from order_api.domain.schemas.order import OrderCreate
from order_api.repositories.order_repository import OrderRepository
from order_api.repositories.product_repository import ProductRepository

logger = logging.getLogger("order_api")

VALID_STATUSES = {"pending", "confirmed", "shipped", "delivered", "cancelled"}


class OrderService:
    def __init__(
        self, order_repo: OrderRepository, product_repo: ProductRepository
    ) -> None:
        self._order_repo = order_repo
        self._product_repo = product_repo

    async def create(self, user_id: int, data: OrderCreate) -> Order:
        """Cria um pedido: valida estoque, calcula total, reduz estoque."""
        items: list[OrderItem] = []
        total = 0.0

        for item_data in data.items:
            product = await self._product_repo.get(item_data.product_id)
            if not product:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Produto {item_data.product_id} não encontrado",
                )
            if not product.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Produto {product.name} está inativo",
                )
            if product.stock < item_data.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Estoque insuficiente para {product.name} (disponível: {product.stock})",
                )

            # Reduz estoque
            product.stock -= item_data.quantity

            item = OrderItem(
                product_id=product.id,
                quantity=item_data.quantity,
                unit_price=float(product.price),
            )
            items.append(item)
            total += float(product.price) * item_data.quantity

        order = Order(user_id=user_id, total=total, items=items)
        order = await self._order_repo.create(order)

        logger.info(
            "Order created",
            extra={
                "custom_dimensions": {
                    "order_id": order.id,
                    "user_id": user_id,
                    "total": total,
                }
            },
        )
        return order

    async def get_by_id(self, order_id: int) -> Order | None:
        return await self._order_repo.get_with_items(order_id)

    async def get_by_user(
        self, user_id: int, skip: int = 0, limit: int = 100
    ) -> list[Order]:
        return await self._order_repo.get_by_user(user_id, skip=skip, limit=limit)

    async def get_all(self, skip: int = 0, limit: int = 100) -> tuple[list[Order], int]:
        orders = await self._order_repo.get_all(skip=skip, limit=limit)
        total = await self._order_repo.count()
        return orders, total

    async def update_status(self, order_id: int, new_status: str) -> Order:
        """Atualiza o status de um pedido com validação de transição."""
        if new_status not in VALID_STATUSES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido. Válidos: {', '.join(VALID_STATUSES)}",
            )

        order = await self._order_repo.get(order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Pedido não encontrado"
            )

        if order.status == "cancelled":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Pedido cancelado não pode ser alterado",
            )

        order.status = new_status
        order = await self._order_repo.update(order)

        logger.info(
            "Order status updated",
            extra={
                "custom_dimensions": {"order_id": order_id, "new_status": new_status}
            },
        )
        return order

    async def cancel(self, order_id: int) -> Order:
        """Cancela um pedido e devolve estoque."""
        order = await self._order_repo.get_with_items(order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Pedido não encontrado"
            )

        if order.status == "cancelled":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Pedido já está cancelado",
            )

        # Devolve estoque
        for item in order.items:
            product = await self._product_repo.get(item.product_id)
            if product:
                product.stock += item.quantity

        order.status = "cancelled"
        order = await self._order_repo.update(order)

        logger.info(
            "Order cancelled", extra={"custom_dimensions": {"order_id": order_id}}
        )
        return order

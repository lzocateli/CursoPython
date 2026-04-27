"""Testes unitários — OrderService."""

from unittest.mock import MagicMock

import pytest

from order_api.domain.schemas.order import OrderCreate, OrderItemCreate
from order_api.services.order_service import OrderService


@pytest.fixture
def order_service(mock_order_repo, mock_product_repo):
    return OrderService(mock_order_repo, mock_product_repo)


def _make_product(
    id: int = 1, price: float = 10.0, stock: int = 50, is_active: bool = True
):
    p = MagicMock()
    p.id = id
    p.name = f"Product {id}"
    p.price = price
    p.stock = stock
    p.is_active = is_active
    return p


class TestOrderServiceCreate:
    async def test_create_order_success(
        self, order_service, mock_order_repo, mock_product_repo
    ):
        product = _make_product(id=1, price=25.0, stock=100)
        mock_product_repo.get.return_value = product

        order_mock = MagicMock()
        order_mock.id = 1
        order_mock.user_id = 42
        order_mock.total = 50.0
        mock_order_repo.create.return_value = order_mock

        data = OrderCreate(items=[OrderItemCreate(product_id=1, quantity=2)])
        result = await order_service.create(user_id=42, data=data)

        assert result.id == 1
        mock_order_repo.create.assert_called_once()

    async def test_create_order_product_not_found(
        self, order_service, mock_product_repo
    ):
        mock_product_repo.get.return_value = None

        from fastapi import HTTPException

        data = OrderCreate(items=[OrderItemCreate(product_id=999, quantity=1)])
        with pytest.raises(HTTPException) as exc_info:
            await order_service.create(user_id=1, data=data)
        assert exc_info.value.status_code == 404

    async def test_create_order_insufficient_stock(
        self, order_service, mock_product_repo
    ):
        product = _make_product(stock=0)
        mock_product_repo.get.return_value = product

        from fastapi import HTTPException

        data = OrderCreate(items=[OrderItemCreate(product_id=1, quantity=5)])
        with pytest.raises(HTTPException) as exc_info:
            await order_service.create(user_id=1, data=data)
        assert exc_info.value.status_code == 400

    async def test_create_order_inactive_product(
        self, order_service, mock_product_repo
    ):
        product = _make_product(is_active=False)
        mock_product_repo.get.return_value = product

        from fastapi import HTTPException

        data = OrderCreate(items=[OrderItemCreate(product_id=1, quantity=1)])
        with pytest.raises(HTTPException) as exc_info:
            await order_service.create(user_id=1, data=data)
        assert exc_info.value.status_code == 400


class TestOrderServiceUpdateStatus:
    async def test_update_status_success(self, order_service, mock_order_repo):
        order = MagicMock()
        order.id = 1
        order.status = "pending"
        mock_order_repo.get.return_value = order
        mock_order_repo.update.return_value = order

        result = await order_service.update_status(1, "confirmed")
        assert result.status == "confirmed"

    async def test_update_status_invalid(self, order_service):
        from fastapi import HTTPException

        with pytest.raises(HTTPException) as exc_info:
            await order_service.update_status(1, "invalid_status")
        assert exc_info.value.status_code == 400

    async def test_update_cancelled_order_fails(self, order_service, mock_order_repo):
        order = MagicMock()
        order.status = "cancelled"
        mock_order_repo.get.return_value = order

        from fastapi import HTTPException

        with pytest.raises(HTTPException) as exc_info:
            await order_service.update_status(1, "confirmed")
        assert exc_info.value.status_code == 400

"""Testes unitários — ProductService."""

from unittest.mock import MagicMock

import pytest

from order_api.domain.schemas.product import ProductCreate, ProductUpdate
from order_api.services.product_service import ProductService


@pytest.fixture
def product_service(mock_product_repo, mock_redis):
    return ProductService(mock_product_repo, mock_redis)


class TestProductServiceCreate:
    async def test_create_product(self, product_service, mock_product_repo):
        product_mock = MagicMock()
        product_mock.id = 1
        product_mock.name = "Widget"
        mock_product_repo.create.return_value = product_mock

        data = ProductCreate(name="Widget", price=9.99, stock=100)
        result = await product_service.create(data)

        mock_product_repo.create.assert_called_once()
        assert result.id == 1


class TestProductServiceGetById:
    async def test_get_from_db_on_cache_miss(
        self, product_service, mock_product_repo, mock_redis
    ):
        product_mock = MagicMock()
        product_mock.id = 1
        product_mock.name = "Widget"
        product_mock.price = 9.99
        mock_product_repo.get.return_value = product_mock

        result = await product_service.get_by_id(1)

        assert result is not None
        assert result.id == 1
        mock_redis.setex.assert_called_once()

    async def test_returns_none_for_missing(self, product_service, mock_product_repo):
        mock_product_repo.get.return_value = None
        result = await product_service.get_by_id(999)
        assert result is None


class TestProductServiceUpdate:
    async def test_update_invalidates_cache(
        self, product_service, mock_product_repo, mock_redis
    ):
        product_mock = MagicMock()
        product_mock.id = 1
        mock_product_repo.get.return_value = product_mock
        mock_product_repo.update.return_value = product_mock

        data = ProductUpdate(name="Updated Widget")
        await product_service.update(1, data)

        mock_redis.delete.assert_called_once_with("product:1")

    async def test_update_not_found_raises(self, product_service, mock_product_repo):
        mock_product_repo.get.return_value = None

        from fastapi import HTTPException

        with pytest.raises(HTTPException) as exc_info:
            await product_service.update(999, ProductUpdate(name="X"))
        assert exc_info.value.status_code == 404

"""Testes de integração — Products API."""

import pytest
from httpx import AsyncClient


@pytest.mark.skip(
    reason="Requer stack completa (DB + Redis). Executar com docker compose up."
)
class TestProductsAPI:
    """Testes end-to-end dos endpoints de produtos.

    Pré-requisito: docker compose up (SQL Server + Redis rodando).
    """

    async def test_create_product_as_admin(
        self, async_client: AsyncClient, admin_token: str
    ):
        response = await async_client.post(
            "/api/v1/products",
            json={
                "name": "Widget",
                "price": 29.99,
                "stock": 100,
                "category": "hardware",
            },
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Widget"
        assert data["price"] == 29.99

    async def test_create_product_as_user_forbidden(
        self, async_client: AsyncClient, auth_token: str
    ):
        response = await async_client.post(
            "/api/v1/products",
            json={"name": "Forbidden", "price": 1.0, "stock": 1},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert response.status_code == 403

    async def test_list_products(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/products")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data

    async def test_get_product_not_found(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/products/99999")
        assert response.status_code == 404

    async def test_update_product(self, async_client: AsyncClient, admin_token: str):
        # Cria
        create_resp = await async_client.post(
            "/api/v1/products",
            json={"name": "To Update", "price": 10.0, "stock": 50},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        product_id = create_resp.json()["id"]

        # Atualiza
        response = await async_client.put(
            f"/api/v1/products/{product_id}",
            json={"name": "Updated Widget", "price": 19.99},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Widget"

    async def test_delete_product(self, async_client: AsyncClient, admin_token: str):
        create_resp = await async_client.post(
            "/api/v1/products",
            json={"name": "To Delete", "price": 5.0, "stock": 10},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        product_id = create_resp.json()["id"]

        response = await async_client.delete(
            f"/api/v1/products/{product_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert response.status_code == 204

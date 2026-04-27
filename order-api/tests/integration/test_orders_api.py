"""Testes de integração — Orders API."""

import pytest
from httpx import AsyncClient


@pytest.mark.skip(
    reason="Requer stack completa (DB + Redis). Executar com docker compose up."
)
class TestOrdersAPI:
    """Testes end-to-end dos endpoints de pedidos.

    Pré-requisito: docker compose up (SQL Server + Redis rodando) + produto criado.
    """

    async def test_create_order(self, async_client: AsyncClient, auth_token: str):
        response = await async_client.post(
            "/api/v1/orders",
            json={"items": [{"product_id": 1, "quantity": 2}]},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "pending"
        assert len(data["items"]) == 1

    async def test_create_order_unauthenticated(self, async_client: AsyncClient):
        response = await async_client.post(
            "/api/v1/orders",
            json={"items": [{"product_id": 1, "quantity": 1}]},
        )
        assert response.status_code == 401

    async def test_list_orders(self, async_client: AsyncClient, auth_token: str):
        response = await async_client.get(
            "/api/v1/orders",
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "items" in data

    async def test_get_order(self, async_client: AsyncClient, auth_token: str):
        # Cria pedido
        create_resp = await async_client.post(
            "/api/v1/orders",
            json={"items": [{"product_id": 1, "quantity": 1}]},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        order_id = create_resp.json()["id"]

        # Busca
        response = await async_client.get(
            f"/api/v1/orders/{order_id}",
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert response.status_code == 200
        assert response.json()["id"] == order_id

    async def test_update_order_status_admin(
        self, async_client: AsyncClient, admin_token: str, auth_token: str
    ):
        # Cria como user
        create_resp = await async_client.post(
            "/api/v1/orders",
            json={"items": [{"product_id": 1, "quantity": 1}]},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        order_id = create_resp.json()["id"]

        # Admin atualiza status
        response = await async_client.patch(
            f"/api/v1/orders/{order_id}/status",
            json={"status": "confirmed"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "confirmed"

    async def test_cancel_order(self, async_client: AsyncClient, auth_token: str):
        create_resp = await async_client.post(
            "/api/v1/orders",
            json={"items": [{"product_id": 1, "quantity": 1}]},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        order_id = create_resp.json()["id"]

        response = await async_client.delete(
            f"/api/v1/orders/{order_id}",
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "cancelled"

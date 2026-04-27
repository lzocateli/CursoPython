"""Testes de integração — Auth API."""

import pytest
from httpx import ASGITransport, AsyncClient


@pytest.mark.skip(reason="Requer stack completa (DB + Redis). Executar com docker compose up.")
class TestAuthAPI:
    """Testes end-to-end dos endpoints de autenticação.

    Pré-requisito: docker compose up (SQL Server + Redis rodando).
    """

    async def test_register_and_login(self, async_client: AsyncClient):
        # Register
        response = await async_client.post(
            "/api/v1/auth/register",
            json={"email": "newuser@test.com", "password": "Test1234!"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@test.com"

        # Login
        response = await async_client.post(
            "/api/v1/auth/login",
            json={"email": "newuser@test.com", "password": "Test1234!"},
        )
        assert response.status_code == 200
        tokens = response.json()
        assert "access_token" in tokens
        assert "refresh_token" in tokens
        assert tokens["token_type"] == "bearer"

    async def test_register_duplicate_email(self, async_client: AsyncClient):
        await async_client.post(
            "/api/v1/auth/register",
            json={"email": "dup@test.com", "password": "Test1234!"},
        )
        response = await async_client.post(
            "/api/v1/auth/register",
            json={"email": "dup@test.com", "password": "Test1234!"},
        )
        assert response.status_code == 409

    async def test_login_wrong_password(self, async_client: AsyncClient):
        await async_client.post(
            "/api/v1/auth/register",
            json={"email": "wp@test.com", "password": "Test1234!"},
        )
        response = await async_client.post(
            "/api/v1/auth/login",
            json={"email": "wp@test.com", "password": "WrongPassword!"},
        )
        assert response.status_code == 401

    async def test_refresh_token(self, async_client: AsyncClient):
        # Register + Login
        await async_client.post(
            "/api/v1/auth/register",
            json={"email": "refresh@test.com", "password": "Test1234!"},
        )
        login_resp = await async_client.post(
            "/api/v1/auth/login",
            json={"email": "refresh@test.com", "password": "Test1234!"},
        )
        tokens = login_resp.json()

        # Refresh
        response = await async_client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": tokens["refresh_token"]},
        )
        assert response.status_code == 200
        new_tokens = response.json()
        assert "access_token" in new_tokens

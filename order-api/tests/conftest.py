"""Fixtures compartilhadas para testes."""

from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient

from order_api.config.settings import Settings
from order_api.core.security import create_access_token, hash_password
from order_api.main import app

# ── Settings de teste ──


@pytest.fixture
def test_settings() -> Settings:
    return Settings(
        environment="test",
        jwt_secret_key="test-secret-key-do-not-use-in-prod",
        sqlserver_url="sqlite+aiosqlite:///",
        oracle_url="sqlite+aiosqlite:///",
        redis_host="localhost",
        redis_password="test",
        azure_keyvault_url="",
        appinsights_connection_string="",
    )


# ── Client HTTP de teste ──


@pytest.fixture
def sync_client() -> TestClient:
    return TestClient(app)


@pytest.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


# ── Mock Redis ──


@pytest.fixture
def mock_redis():
    redis = AsyncMock()
    redis.get = AsyncMock(return_value=None)
    redis.setex = AsyncMock()
    redis.delete = AsyncMock()
    redis.ping = AsyncMock()
    return redis


# ── Mock Repositories ──


@pytest.fixture
def mock_user_repo():
    repo = AsyncMock()
    repo.get = AsyncMock(return_value=None)
    repo.get_by_email = AsyncMock(return_value=None)
    repo.create = AsyncMock()
    return repo


@pytest.fixture
def mock_product_repo():
    repo = AsyncMock()
    repo.get = AsyncMock(return_value=None)
    repo.get_all = AsyncMock(return_value=[])
    repo.count = AsyncMock(return_value=0)
    repo.create = AsyncMock()
    repo.update = AsyncMock()
    repo.delete = AsyncMock()
    return repo


@pytest.fixture
def mock_order_repo():
    repo = AsyncMock()
    repo.get = AsyncMock(return_value=None)
    repo.get_with_items = AsyncMock(return_value=None)
    repo.get_by_user = AsyncMock(return_value=[])
    repo.get_all = AsyncMock(return_value=[])
    repo.count = AsyncMock(return_value=0)
    repo.create = AsyncMock()
    repo.update = AsyncMock()
    return repo


# ── Factories ──


@pytest.fixture
def user_factory():
    """Factory para criar objetos User de teste."""

    def _make(
        id: int = 1,
        email: str = "test@example.com",
        role: str = "user",
        is_active: bool = True,
    ):
        user = MagicMock()
        user.id = id
        user.email = email
        user.hashed_password = hash_password("Test1234!")
        user.role = role
        user.is_active = is_active
        return user

    return _make


@pytest.fixture
def auth_token(test_settings) -> str:
    """Token JWT válido para testes."""
    return create_access_token(
        data={"sub": "1", "role": "user", "email": "test@example.com"},
        settings=test_settings,
    )


@pytest.fixture
def admin_token(test_settings) -> str:
    """Token JWT de admin para testes."""
    return create_access_token(
        data={"sub": "1", "role": "admin", "email": "admin@example.com"},
        settings=test_settings,
    )

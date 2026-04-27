"""Testes unitários — Security (JWT e password hashing)."""

from datetime import timedelta

import pytest

from order_api.config.settings import Settings
from order_api.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


@pytest.fixture
def settings() -> Settings:
    return Settings(
        jwt_secret_key="test-secret",
        jwt_algorithm="HS256",
        jwt_access_token_expire_minutes=30,
        jwt_refresh_token_expire_minutes=1440,
    )


class TestPasswordHashing:
    def test_hash_and_verify(self):
        password = "MyStr0ngP@ss!"
        hashed = hash_password(password)
        assert hashed != password
        assert verify_password(password, hashed)

    def test_wrong_password_fails(self):
        hashed = hash_password("correct")
        assert not verify_password("wrong", hashed)

    def test_different_hashes_for_same_password(self):
        h1 = hash_password("same")
        h2 = hash_password("same")
        assert h1 != h2  # bcrypt usa salt aleatório


class TestJWT:
    def test_create_and_decode_access_token(self, settings):
        data = {"sub": "42", "role": "user", "email": "u@test.com"}
        token = create_access_token(data, settings)
        payload = decode_token(token, settings)

        assert payload["sub"] == "42"
        assert payload["role"] == "user"
        assert payload["type"] == "access"

    def test_create_and_decode_refresh_token(self, settings):
        data = {"sub": "42", "role": "admin", "email": "a@test.com"}
        token = create_refresh_token(data, settings)
        payload = decode_token(token, settings)

        assert payload["sub"] == "42"
        assert payload["type"] == "refresh"

    def test_expired_token_raises(self, settings):
        from fastapi import HTTPException

        data = {"sub": "1", "role": "user", "email": "u@test.com"}
        token = create_access_token(data, settings, expires_delta=timedelta(seconds=-1))

        with pytest.raises(HTTPException) as exc_info:
            decode_token(token, settings)
        assert exc_info.value.status_code == 401

    def test_invalid_token_raises(self, settings):
        from fastapi import HTTPException

        with pytest.raises(HTTPException) as exc_info:
            decode_token("invalid.token.here", settings)
        assert exc_info.value.status_code == 401

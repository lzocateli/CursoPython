"""Service — User (registro, login, JWT)."""

import logging

from fastapi import HTTPException, status

from order_api.config.settings import Settings
from order_api.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)
from order_api.domain.models.user import User
from order_api.domain.schemas.token import TokenResponse
from order_api.domain.schemas.user import UserCreate
from order_api.repositories.user_repository import UserRepository

logger = logging.getLogger("order_api")


class UserService:
    def __init__(self, repo: UserRepository, settings: Settings) -> None:
        self._repo = repo
        self._settings = settings

    async def register(self, data: UserCreate) -> User:
        """Registra um novo usuário."""
        existing = await self._repo.get_by_email(data.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Email já registrado"
            )

        user = User(
            email=data.email,
            hashed_password=hash_password(data.password),
            role=data.role,
        )
        user = await self._repo.create(user)
        logger.info(
            "User registered",
            extra={"custom_dimensions": {"user_id": user.id, "email": user.email}},
        )
        return user

    async def login(self, email: str, password: str) -> TokenResponse:
        """Autentica usuário e retorna tokens JWT."""
        user = await self._repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Usuário inativo"
            )

        token_data = {"sub": str(user.id), "role": user.role, "email": user.email}
        access_token = create_access_token(token_data, self._settings)
        refresh_token = create_refresh_token(token_data, self._settings)

        logger.info("User logged in", extra={"custom_dimensions": {"user_id": user.id}})

        return TokenResponse(access_token=access_token, refresh_token=refresh_token)

    async def refresh(self, user_data: dict) -> TokenResponse:
        """Gera novos tokens a partir de um refresh token válido."""
        token_data = {
            "sub": user_data["sub"],
            "role": user_data["role"],
            "email": user_data["email"],
        }
        access_token = create_access_token(token_data, self._settings)
        refresh_token = create_refresh_token(token_data, self._settings)
        return TokenResponse(access_token=access_token, refresh_token=refresh_token)

    async def get_by_id(self, user_id: int) -> User | None:
        return await self._repo.get(user_id)

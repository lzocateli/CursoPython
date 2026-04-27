"""Endpoints de autenticação — register, login, refresh."""

from fastapi import APIRouter, Depends, HTTPException, status

from order_api.api.deps import get_user_service
from order_api.config.settings import Settings, get_settings
from order_api.core.security import decode_token
from order_api.domain.schemas.token import RefreshTokenRequest, TokenResponse
from order_api.domain.schemas.user import UserCreate, UserLogin, UserResponse
from order_api.services.user_service import UserService

router = APIRouter()


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
async def register(
    data: UserCreate,
    service: UserService = Depends(get_user_service),
):
    """Registra um novo usuário."""
    user = await service.register(data)
    return user


@router.post("/login", response_model=TokenResponse)
async def login(
    data: UserLogin,
    service: UserService = Depends(get_user_service),
):
    """Autentica e retorna tokens JWT."""
    return await service.login(data.email, data.password)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    data: RefreshTokenRequest,
    service: UserService = Depends(get_user_service),
    settings: Settings = Depends(get_settings),
):
    """Renova tokens a partir de um refresh token válido."""
    payload = decode_token(data.refresh_token, settings)
    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token type inválido"
        )
    return await service.refresh(payload)

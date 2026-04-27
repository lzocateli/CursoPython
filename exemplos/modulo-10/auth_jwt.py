"""
Módulo 10 — Autenticação e Autorização com JWT
================================================
Fluxo completo: hash de senha (passlib/bcrypt), geração de access e
refresh tokens (python-jose), decodificação, dependency de usuário
atual e factory de autorização por role para FastAPI.
"""

from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, List

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

# --- Configurações (em produção, vêm do Key Vault / settings) ---
SECRET_KEY = "TROCAR-POR-CHAVE-SEGURA-DE-256-BITS"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

# --- Esquema OAuth2 do FastAPI (endpoint de login) ---
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")

# --- Contexto de hashing (bcrypt) ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ============================
# Funções de senha
# ============================


def hash_password(plain_password: str) -> str:
    """Gera o hash bcrypt de uma senha em texto puro."""
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Compara senha em texto puro com o hash armazenado."""
    return pwd_context.verify(plain_password, hashed_password)


# ============================
# Funções de token
# ============================


def _create_token(data: Dict[str, Any], expires_delta: timedelta) -> str:
    """Cria um JWT com payload e expiração."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_access_token(subject: str, role: str) -> str:
    """Gera access token de curta duração com subject e role."""
    return _create_token(
        data={"sub": subject, "role": role, "type": "access"},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(subject: str) -> str:
    """Gera refresh token de longa duração (apenas subject)."""
    return _create_token(
        data={"sub": subject, "type": "refresh"},
        expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    )


def decode_token(token: str) -> Dict[str, Any]:
    """Decodifica e valida um JWT. Levanta JWTError se inválido/expirado."""
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])


# ============================
# Dependencies do FastAPI
# ============================


async def get_current_user(token: str = Depends(oauth2_scheme)) -> Dict[str, Any]:
    """
    Dependency que extrai o usuário atual do access token.
    Retorna o payload decodificado {"sub": ..., "role": ...}.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido ou expirado",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token)
        if payload.get("type") != "access" or payload.get("sub") is None:
            raise credentials_exception
        return payload
    except JWTError:
        raise credentials_exception


def require_role(allowed_roles: List[str]) -> Callable:
    """
    Factory que cria uma dependency exigindo roles específicas.
    Uso: @router.get("/admin", dependencies=[Depends(require_role(["admin"]))])
    """

    async def role_checker(
        current_user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        if current_user.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permissão insuficiente",
            )
        return current_user

    return role_checker

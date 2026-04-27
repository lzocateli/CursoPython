# Módulo 10 — Autenticação e Autorização

## Visão Geral

Neste módulo implementamos **autenticação** (quem é você?) e **autorização** (o que você pode fazer?) usando JWT + OAuth2 Password Flow no FastAPI, com suporte a RBAC e refresh tokens.

---

## 1. Autenticação vs Autorização

| Conceito | Pergunta | Exemplo |
|----------|----------|---------|
| **Authentication** (AuthN) | Quem é você? | Login com email/senha → JWT |
| **Authorization** (AuthZ) | O que você pode fazer? | `admin` pode deletar; `user` só lê |

---

## 2. Stack de Segurança

| Lib | Função | Equivalente C#/Java |
|-----|--------|---------------------|
| `python-jose[cryptography]` | Geração e validação de JWT | `System.IdentityModel.Tokens.Jwt` / `io.jsonwebtoken` |
| `passlib[bcrypt]` | Hashing de senhas | `BCrypt.Net` / `BCrypt` |
| `fastapi.security` | OAuth2PasswordBearer, Depends | `[Authorize]` / Spring Security |

---

## 3. Hashing de Senhas

**Nunca** armazene senhas em texto puro. Use bcrypt:

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Gera hash bcrypt da senha."""
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    """Verifica senha contra o hash armazenado."""
    return pwd_context.verify(plain, hashed)
```

---

## 4. Geração e Validação de JWT

```python
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt

ALGORITHM = "HS256"


def create_access_token(
    data: dict,
    secret_key: str,
    expires_minutes: int = 30,
) -> str:
    """Cria um JWT com payload e expiração."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, secret_key, algorithm=ALGORITHM)


def create_refresh_token(
    data: dict,
    secret_key: str,
    expires_days: int = 7,
) -> str:
    """Cria um refresh token com validade longa."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=expires_days)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, secret_key, algorithm=ALGORITHM)


def decode_token(token: str, secret_key: str) -> dict:
    """Decodifica e valida um JWT. Levanta JWTError se inválido."""
    return jwt.decode(token, secret_key, algorithms=[ALGORITHM])
```

### Payload do Token

```json
{
  "sub": "42",
  "role": "admin",
  "exp": 1700000000,
  "type": "access"
}
```

- `sub` — ID do usuário (sempre string no JWT)
- `role` — papel para autorização
- `exp` — expiração (epoch UTC)
- `type` — distingue `access` de `refresh`

---

## 5. OAuth2 Password Flow no FastAPI

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    user_service: UserService = Depends(get_user_service),
    settings: Settings = Depends(get_settings),
) -> User:
    """Extrai e valida o usuário a partir do JWT."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido ou expirado",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token, settings.jwt_secret_key)
        if payload.get("type") != "access":
            raise credentials_exception
        user_id = int(payload.get("sub"))
    except (JWTError, ValueError, TypeError):
        raise credentials_exception

    user = await user_service.get_by_id(user_id)
    if user is None:
        raise credentials_exception
    return user
```

### Endpoint de Login

```python
from fastapi import APIRouter
from order_api.domain.schemas.token import TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token", response_model=TokenResponse)
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    user_service: UserService = Depends(get_user_service),
    settings: Settings = Depends(get_settings),
):
    user = await user_service.authenticate(form.username, form.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos",
        )

    access_token = create_access_token(
        data={"sub": str(user.id), "role": user.role},
        secret_key=settings.jwt_secret_key,
    )
    refresh_token = create_refresh_token(
        data={"sub": str(user.id), "role": user.role},
        secret_key=settings.jwt_secret_key,
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )
```

---

## 6. RBAC — Role-Based Access Control

```python
from functools import wraps
from typing import Callable


def require_role(*allowed_roles: str) -> Callable:
    """Factory de dependência que exige um papel específico."""

    async def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permissão insuficiente",
            )
        return current_user

    return role_checker
```

### Protegendo Rotas

```python
@router.get("/admin/stats")
async def admin_stats(user: User = Depends(require_role("admin"))):
    """Apenas admins acessam."""
    return {"total_orders": 42}


@router.get("/orders")
async def list_orders(user: User = Depends(require_role("admin", "user"))):
    """Admin e user acessam."""
    return {"orders": [...]}
```

---

## 7. Refresh Token — Fluxo Completo

```
1. Client faz login → recebe access_token (30min) + refresh_token (7d)
2. Access token expira → Client envia refresh_token
3. Server valida refresh → emite NOVO access_token + NOVO refresh_token
4. Refresh token expira → Client precisa fazer login novamente
```

```python
@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    refresh_token: str,
    user_service: UserService = Depends(get_user_service),
    settings: Settings = Depends(get_settings),
):
    try:
        payload = decode_token(refresh_token, settings.jwt_secret_key)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Token inválido")
        user_id = int(payload["sub"])
    except (JWTError, ValueError):
        raise HTTPException(status_code=401, detail="Refresh token inválido")

    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="Usuário não encontrado")

    return TokenResponse(
        access_token=create_access_token(
            {"sub": str(user.id), "role": user.role}, settings.jwt_secret_key
        ),
        refresh_token=create_refresh_token(
            {"sub": str(user.id), "role": user.role}, settings.jwt_secret_key
        ),
        token_type="bearer",
    )
```

---

## 8. Menção — Azure AD / Entra ID

Para cenários corporativos, substitua o Password Flow por **Azure AD (Entra ID)**:
- Tokens OAuth2 emitidos pelo Azure AD
- Validação via JWKS (chaves públicas da Microsoft)
- SSO, MFA e Conditional Access nativos
- Ideal para APIs internas e microsserviços

---

## Resumo

| Conceito | Implementação |
|----------|---------------|
| Hashing | `passlib` + bcrypt |
| JWT | `python-jose` (HS256) |
| OAuth2 Flow | `OAuth2PasswordBearer` + `Depends` |
| RBAC | `require_role()` factory |
| Refresh | Endpoint `/refresh` com token rotativo |

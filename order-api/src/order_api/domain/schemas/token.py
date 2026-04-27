"""Schemas Pydantic — Token (JWT)."""

from pydantic import BaseModel


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    role: str
    type: str  # "access" | "refresh"
    exp: int


class RefreshTokenRequest(BaseModel):
    refresh_token: str

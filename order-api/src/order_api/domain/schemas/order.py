"""Schemas Pydantic — Order (request/response)."""

from datetime import datetime

from pydantic import BaseModel, Field


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, default=1)


class OrderCreate(BaseModel):
    items: list[OrderItemCreate] = Field(min_length=1)


class OrderUpdate(BaseModel):
    status: str | None = None


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: float

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: int
    user_id: int
    status: str
    total: float
    items: list[OrderItemResponse]
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class PaginatedOrderResponse(BaseModel):
    items: list[OrderResponse]
    total: int
    skip: int
    limit: int

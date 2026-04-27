"""Endpoints de produtos — CRUD com cache Redis."""

from fastapi import APIRouter, Depends, HTTPException, Query, status

from order_api.api.deps import get_product_service, require_role
from order_api.domain.schemas.product import (
    PaginatedProductResponse,
    ProductCreate,
    ProductResponse,
    ProductUpdate,
)
from order_api.services.product_service import ProductService

router = APIRouter()


@router.get("", response_model=PaginatedProductResponse)
async def list_products(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    category: str | None = Query(default=None),
    service: ProductService = Depends(get_product_service),
):
    """Lista produtos paginados, com filtro opcional por categoria."""
    if category:
        products = await service.search_by_category(category, skip=skip, limit=limit)
        return PaginatedProductResponse(
            items=products, total=len(products), skip=skip, limit=limit
        )

    products, total = await service.get_all(skip=skip, limit=limit)
    return PaginatedProductResponse(items=products, total=total, skip=skip, limit=limit)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):
    """Busca produto por ID (com cache)."""
    product = await service.get_by_id(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Produto não encontrado"
        )
    return product


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    data: ProductCreate,
    service: ProductService = Depends(get_product_service),
    _: dict = Depends(require_role("admin")),
):
    """Cria um novo produto (admin only)."""
    return await service.create(data)


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    data: ProductUpdate,
    service: ProductService = Depends(get_product_service),
    _: dict = Depends(require_role("admin")),
):
    """Atualiza um produto (admin only)."""
    return await service.update(product_id, data)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
    _: dict = Depends(require_role("admin")),
):
    """Remove um produto (admin only)."""
    await service.delete(product_id)

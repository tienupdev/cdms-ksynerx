from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/Products", tags=["products"])


@router.get("")
def get_products() -> dict:
    return {"status": "OK", "items": []}


@router.post("")
def create_new_products() -> dict:
    return {"status": "OK"}


@router.get("/{product_sku}")
def get_product_by_sku(product_sku: str) -> dict:
    return {"status": "OK", "item": {"sku": product_sku}}


@router.put("/{id}")
def update_product_by_id(id: str, product_data: dict) -> dict:
    return {"status": "OK"}

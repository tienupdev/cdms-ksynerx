from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/Products", tags=["products"])


@router.get("")
def get_products() -> dict:
    return {"status": "OK", "items": []}


@router.post("")
def create_new_products() -> dict:
    return {"status": "OK"}


@router.get("/inventories")
def get_inventories(
    PartnerSKU: str, SKUs: list[str], FromDate: str, ToDate: str
) -> dict:
    return {"status": "OK"}


@router.get("/inventory/audit")
def get_inventory_audit(
    WarehouseCode: str, PartnerSKU: str, AuditDate: str, TransDesc: str
) -> dict:
    return {"status": "OK"}


@router.get("/{partnerSKU}")
def get_product_by_sku(partnerSKU: str) -> dict:
    return {"status": "OK", "item": {"sku": partnerSKU}}


@router.put("/{id}")
def update_product_by_id(id: str, product_data: dict) -> dict:
    return {"status": "OK"}

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Query, Request

router = APIRouter(prefix="/api/v1/Products", tags=["products"])


@router.get("/inventories")
def get_inventories(
    request: Request,
    PartnerSKU: str | None = None,
    SKUs: list[str] | None = Query(default=None),
    FromDate: datetime | None = None,
    ToDate: datetime | None = None,
) -> dict:
    items = request.app.state.inventory.get_snapshot(FromDate, ToDate, PartnerSKU, SKUs)
    return {"status": "OK", "items": items}

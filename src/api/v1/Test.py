from __future__ import annotations

from fastapi import APIRouter

from src import services

router = APIRouter(prefix="/api/v1/Test", tags=["test"])


@router.get("/change-count")
async def get_inventory_change_count() -> dict:
    count = await services.get_inventory_change_count()
    return {"count": count}

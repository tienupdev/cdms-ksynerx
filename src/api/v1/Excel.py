from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/Excel", tags=["excel"])


@router.post("")
def upload_excel() -> dict:
    return {"status": "OK"}

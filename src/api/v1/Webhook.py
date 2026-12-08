from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/Webhooks", tags=["webhooks"])


# @router.post("")
# def upload_excel() -> dict:
#     return {"status": "OK"}

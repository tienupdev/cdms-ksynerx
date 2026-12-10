from __future__ import annotations

from fastapi import APIRouter, Request

from src import services

router = APIRouter(prefix="/api/v1/Webhooks", tags=["webhooks"])


@router.post("")
async def receive_webhook(request: Request) -> dict:
    return await services.process_webhook(await request.body())

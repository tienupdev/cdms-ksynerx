from __future__ import annotations

from fastapi import APIRouter, UploadFile

from src.api._exceptions import BadRequestException

from ... import services

router = APIRouter(prefix="/api/v1/Excel", tags=["excel"])


@router.post("/upload")
async def upload_excel(file: UploadFile) -> dict:
    """Receive inventory Excel files. Only accept .xlsx extension."""

    if not file.filename or not file.filename.endswith(".xlsx"):
        raise BadRequestException("Only .xlsx files are allowed.")

    return await services.process_excel(file)

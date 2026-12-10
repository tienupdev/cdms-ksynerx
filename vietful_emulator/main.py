from __future__ import annotations

import logging
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from config import APP_VERSION

from .api import ROUTERS

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    http = httpx.AsyncClient(timeout=10.0)

    try:
        yield
    finally:
        await http.aclose()


app = FastAPI(title="VietFul Emulator", version=APP_VERSION, lifespan=lifespan)
for router in ROUTERS:
    app.include_router(router)

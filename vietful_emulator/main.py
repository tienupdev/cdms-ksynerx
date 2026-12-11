from __future__ import annotations

import logging
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from config import APP_VERSION, env

from .api import ROUTERS
from .inventory import Inventory
from .webhook_sender import WebhookSender

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    http = httpx.AsyncClient(timeout=10.0)

    # Init an Inventory instance that can be used in any requests across this app
    app.state.inventory = Inventory()
    app.state.webhook_sender = WebhookSender(http, env.emulator_callback_url)

    try:
        yield
    finally:
        await http.aclose()


app = FastAPI(title="VietFul Emulator", version=APP_VERSION, lifespan=lifespan)
for router in ROUTERS:
    app.include_router(router)

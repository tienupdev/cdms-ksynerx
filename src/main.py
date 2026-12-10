from __future__ import annotations

from fastapi import FastAPI

from config import APP_TITLE, APP_VERSION

from .api import ROUTERS

app = FastAPI(title=APP_TITLE, version=APP_VERSION)
for router in ROUTERS:
    app.include_router(router)

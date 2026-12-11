from __future__ import annotations

import asyncio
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

    # Add reference so tasks aren't garbage-collected
    pending_tasks: set[asyncio.Task] = set()

    def create_webhook_event_task(event: dict) -> None:
        task = asyncio.create_task(app.state.webhook_sender.send(event))
        pending_tasks.add(task)
        task.add_done_callback(pending_tasks.discard)

    async def loop_emit_changes_as_webhooks() -> None:
        while True:
            await asyncio.sleep(env.emit_interval_seconds)

            # Emulate inv change submission via Webhook by changing a random row
            event = app.state.inventory.change_random_row()
            create_webhook_event_task(event)

    emitter = asyncio.create_task(loop_emit_changes_as_webhooks())

    try:
        yield
    finally:
        # on app's shutdown - request cancellation on all tasks
        for task in (*pending_tasks, *([emitter] if emitter else [])):
            task.cancel()

        # after requesting, we have to wait until they are really cancelled
        await asyncio.gather(
            *pending_tasks, *([emitter] if emitter else []), return_exceptions=True
        )
        await http.aclose()


app = FastAPI(title="VietFul Emulator", version=APP_VERSION, lifespan=lifespan)
for router in ROUTERS:
    app.include_router(router)

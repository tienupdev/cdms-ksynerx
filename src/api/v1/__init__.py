from __future__ import annotations

from fastapi import APIRouter

from src.api.v1 import Webhook

from . import Excel

ROUTERS_V1: list[APIRouter] = [Excel.router, Webhook.router]

__all__ = ["ROUTERS_V1"]

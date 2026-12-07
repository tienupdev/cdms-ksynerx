from __future__ import annotations

from fastapi import APIRouter

from . import Products

ROUTERS_V1: list[APIRouter] = [
    Products.router,
]

__all__ = ["ROUTERS_V1"]

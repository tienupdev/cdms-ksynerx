from fastapi import APIRouter

from . import Excel, Test, Webhook

ROUTERS_V1: list[APIRouter] = [Excel.router, Webhook.router, Test.router]

__all__ = ["ROUTERS_V1"]

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any, Literal, TypedDict
from uuid import UUID


class InventoryChangeSource(StrEnum):
    POLLING = "polling"
    WEBHOOK = "webhook"
    EXCEL_UPLOAD = "excel_upload"


class InventoryEvent(StrEnum):
    INV_CHANGED = "INV_CHANGED"


PollingStatus = Literal["ok", "failed"]


@dataclass(slots=True)
class Product:
    product_id: UUID
    sku: str
    partner_sku: str
    product_name: str
    unit: str | None = None
    categories: dict[str, Any] | list[Any] | None = None
    source_updated_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


@dataclass(slots=True)
class InventoryCurrentState:
    product_id: UUID
    warehouse_code: str
    condition_type_code: str
    quantity: int
    source_updated_at: datetime
    updated_at: datetime | None = None


@dataclass(slots=True)
class InventoryChange:
    change_id: UUID
    product_id: UUID
    warehouse_code: str
    condition_type_code: str
    source: InventoryChangeSource
    new_quantity: int
    source_event_id: str
    source_updated_at: datetime
    change_reason: str | None = None
    old_quantity: int | None = None
    change_qty: int | None = None
    received_at: datetime | None = None


@dataclass(slots=True)
class PollingProgress:
    job_name: str
    last_successful_from: datetime | None = None
    last_run_at: datetime | None = None
    last_status: PollingStatus | None = None
    updated_at: datetime | None = None


class InventoryChangeInsert(TypedDict):
    product_id: UUID
    warehouse_code: str
    condition_type_code: str
    source: InventoryChangeSource
    change_reason: str | None
    old_quantity: int | None
    new_quantity: int
    change_qty: int | None
    source_event_id: str
    source_updated_at: datetime


class InventoryStatus(StrEnum):
    STORED = "stored"
    DUPLICATE = "duplicate"
    UNCHANGED = "unchanged"
    STALE = "stale"

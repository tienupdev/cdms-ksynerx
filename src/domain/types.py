from enum import StrEnum


class InventoryChangeSource(StrEnum):
    POLLING = "polling"
    WEBHOOK = "webhook"
    EXCEL_UPLOAD = "excel_upload"


class InventoryStatus(StrEnum):
    STORED = "stored"
    DUPLICATE = "duplicate"
    UNCHANGED = "unchanged"
    STALE = "stale"

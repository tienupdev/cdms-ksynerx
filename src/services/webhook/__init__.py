import json
import logging

from src.api._exceptions import BadRequestException, ConflictException
from src.db import MissingBaselineException
from src.domain.types import InventoryEvent
from src.domain.utils import to_utc
from src.services.record_receiver import receive_record

logger = logging.getLogger(__name__)


def _map_inv_changes(payload: dict) -> list[dict]:
    try:
        event_time = to_utc(payload["timestamp"])
        return [
            {
                "sku": item["sku"],
                "partner_sku": item["partnerSKU"],
                "warehouse_code": payload["warehouseCode"],
                "condition_type_code": item["conditionTypeCode"],
                "quantity": None,
                "change_qty": int(item["changeQty"]),
                "event_timestamp": event_time,
                "source_event_id": payload["id"],
                "change_reason": payload.get("changedReason"),
            }
            for item in payload["items"]
        ]
    except (KeyError, TypeError, ValueError, OverflowError, OSError) as e:
        logger.warning("_map_inv_changes failed: %s", str(e))
        raise BadRequestException(f"Error parsing inventory changes: {e}") from None


async def process_webhook(raw: bytes) -> dict:
    try:
        payload = json.loads(raw)
    except ValueError as e:
        logger.warning("process_webhook failed: %s", str(e))
        raise BadRequestException(f"Error parsing JSON body: {str(e)}") from None

    event = payload.get("event")

    if event != InventoryEvent.INV_CHANGED:
        return {"status": "ignored", "event": event}

    # Map items to records with change amount only
    records = _map_inv_changes(payload)
    result: dict = {}
    if records:
        try:
            result = await receive_record(records, source="webhook")
        except MissingBaselineException as e:
            logger.warning("process_webhook failed: %s", str(e))
            raise ConflictException(str(e)) from None

    return {"status": "processed", "records": len(records), **result}

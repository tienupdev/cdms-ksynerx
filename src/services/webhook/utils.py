import logging
from datetime import datetime

import httpx

from config import env
from src.api._exceptions import (
    ConflictException,
    ServiceUnavailableException,
)
from src.db import MissingBaselineException
from src.domain.utils import to_utc
from src.services.record_receiver import receive_record

logger = logging.getLogger(__name__)


async def init_records(record: dict) -> tuple[int, datetime] | None:
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(
                f"{env.vietful_base_url}/api/v1/Products/inventories",
                params={"PartnerSKU": record["partner_sku"]},
            )
            response.raise_for_status()

        for item in response.json()["items"]:
            if (
                item["warehouseCode"] == record["warehouse_code"]
                and item["conditionTypeCode"] == record["condition_type_code"]
            ):
                return int(item["physicalQty"]), to_utc(item["lastUpdatedDate"])
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        raise ServiceUnavailableException("Cannot get inventory from Vietful") from None

    return None


async def receive_changes(records: list[dict]) -> dict:
    """
    If `receive_record` returns error for missing baseline i.e. fresh, blank DB,
    init with the data, and try again.
    """
    try:
        return await receive_record(records, source="webhook")
    except MissingBaselineException:
        for record in records:
            record["baseline"] = await init_records(record)

    # This code can only be reached after a blank DB has been newly initialized
    try:
        return await receive_record(records, source="webhook")
    except MissingBaselineException as e:
        logger.warning("process_webhook failed: %s", str(e))
        raise ConflictException(str(e)) from None

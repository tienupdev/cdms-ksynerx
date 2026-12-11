import random
import uuid
from datetime import datetime, timedelta

from src.domain.types import InventoryEvent
from src.domain.utils import get_now_datetime, to_utc

from .generator import CONDITIONS, PRODUCTS, WAREHOUSES


class Inventory:
    def __init__(self) -> None:
        now = get_now_datetime()

        # Init with the fake data from `generator`, which also utilizes Faker
        self.items = [
            {
                "sku": sku,
                "partnerSKU": partner_sku,
                "warehouseCode": warehouse,
                "conditionTypeCode": condition,
                "physicalQty": random.randint(10, 100),
                "lastUpdatedDate": now,
            }
            for sku, partner_sku in PRODUCTS
            for warehouse in WAREHOUSES
            for condition in CONDITIONS
        ]

    def get_snapshot(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
        partner_sku: str | None,
        skus: list[str] | None,
    ) -> list[dict]:
        snapshot = []
        for item in self.items:
            last_updated = item["lastUpdatedDate"]
            if from_date and last_updated < to_utc(from_date):
                continue
            if to_date and last_updated > to_utc(to_date):
                continue
            if partner_sku and item["partnerSKU"] != partner_sku:
                continue
            if skus and item["sku"] not in skus:
                continue
            snapshot.append({**item, "lastUpdatedDate": last_updated.isoformat()})

        return snapshot

    # Emulates change submission via Webhook by changing a random row
    def change_random_row(self) -> dict:
        item = random.choice(self.items)

        # Randomize but keep the resulting quantity non-negative
        # e.g. `change_qty` >= `- physicalQty`
        change_qty = random.choice(
            [x for x in range(-10, 21) if x != 0 and x >= -item["physicalQty"]]
        )

        item["physicalQty"] += change_qty
        item["lastUpdatedDate"] = max(
            get_now_datetime(), item["lastUpdatedDate"] + timedelta(seconds=1)
        )

        return {
            "id": str(uuid.uuid4()),
            "event": InventoryEvent.INV_CHANGED,
            "timestamp": int(item["lastUpdatedDate"].timestamp()),
            "warehouseCode": item["warehouseCode"],
            "changedReason": "EMULATOR",
            "items": [
                {
                    "sku": item["sku"],
                    "partnerSKU": item["partnerSKU"],
                    "conditionTypeCode": item["conditionTypeCode"],
                    "changeQty": change_qty,
                }
            ],
        }

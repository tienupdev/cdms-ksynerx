from datetime import timedelta
from uuid import uuid4

from src.db import connect
from src.domain.utils import get_now_datetime
from src.services.webhook import utils


async def test_first_webhooks_for_a_new_item(monkeypatch):
    run = uuid4().hex[:8]  # also a new item each run
    sku, partner_sku = f"SKU-{run}", f"PSKU-{run}"
    now = get_now_datetime()

    async def fake_init_records(record):
        return 50, now

    monkeypatch.setattr(utils, "init_records", fake_init_records)

    def event(change_qty, timestamp):
        return {
            "sku": sku,
            "partner_sku": partner_sku,
            "warehouse_code": "WH-HCM",
            "condition_type_code": "SELLABLE",
            "quantity": None,
            "change_qty": change_qty,
            "event_timestamp": timestamp,
            "source_event_id": str(uuid4()),
            "change_reason": "TEST",
        }

    async def stored_quantity():
        async with connect() as conn:
            cursor = await conn.execute(
                """
                SELECT s.quantity FROM inventory_current_state s
                JOIN product p USING (product_id)
                WHERE p.partner_sku = %s
                """,
                (partner_sku,),
            )
            row = await cursor.fetchone()
            assert row is not None
            return row[0]

    first = await utils.receive_changes([event(5, now - timedelta(seconds=1))])
    assert first["stale"] == 1
    assert await stored_quantity() == 50  # not 55 (double counting is not counted)

    second = await utils.receive_changes([event(-3, now + timedelta(seconds=1))])
    assert second["stored"] == 1
    assert await stored_quantity() == 47

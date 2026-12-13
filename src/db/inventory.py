from uuid import UUID

from psycopg import AsyncConnection

from src.domain.types import InventoryStatus

from . import (
    DuplicateException,
    MissingBaselineException,
    StaleException,
    UnchangedException,
)


async def _get_product_id(conn: AsyncConnection, sku: str, partner_sku: str) -> UUID:
    select = "SELECT product_id FROM product WHERE partner_sku = %s"
    cur = await conn.execute(select, (partner_sku,))
    if row := await cur.fetchone():
        return row[0]

    # Unknown product: create a minimal row. Only the SKUs are known here, so the SKU doubles as
    # the name until a real product sync fills it in.
    cur = await conn.execute(
        """
        INSERT INTO product (sku, partner_sku, product_name)
        VALUES (%s, %s, %s)
        ON CONFLICT DO NOTHING
        RETURNING product_id
        """,
        (sku, partner_sku, sku),
    )
    if row := await cur.fetchone():
        return row[0]

    # Nothing returned: either a concurrent insert of the same product (re-select finds it) or
    # this SKU already belongs to a different partner SKU.
    cur = await conn.execute(select, (partner_sku,))
    if row := await cur.fetchone():
        return row[0]
    raise ValueError(f"SKU {sku!r} is already used by a different partner SKU")


async def _lock_item(conn: AsyncConnection, record: dict, product_id: UUID):
    warehouse = record["warehouse_code"]
    condition = record["condition_type_code"]

    await conn.execute(
        "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
        (f"{product_id}|{warehouse}|{condition}",),
    )


async def _init_baseline(conn: AsyncConnection, record: dict, product_id: UUID):
    quantity, timestamp = record["baseline"]
    baseline = {
        **record,
        "event_timestamp": timestamp,
        "source_event_id": f"baseline:{timestamp.isoformat()}",
        "change_reason": None,
    }
    await _insert_inventory_change(
        conn, baseline, product_id, None, "polling", None, quantity
    )
    # upsert to `inventory_current_state`
    await conn.execute(
        """
            INSERT INTO inventory_current_state
                (product_id, warehouse_code, condition_type_code, quantity, source_updated_at)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (product_id, warehouse_code, condition_type_code) DO UPDATE
            SET quantity = EXCLUDED.quantity,
                source_updated_at = GREATEST(
                    inventory_current_state.source_updated_at, EXCLUDED.source_updated_at
                ),
                updated_at = NOW()
            """,
        (
            product_id,
            record["warehouse_code"],
            record["condition_type_code"],
            quantity,
            timestamp,
        ),
    )
    return quantity, timestamp


async def _get_qty_from_change(
    conn: AsyncConnection, record: dict, product_id: UUID, inv_current
):
    warehouse = record["warehouse_code"]
    condition = record["condition_type_code"]
    timestamp = record["event_timestamp"]
    old_qty = inv_current[0] if inv_current else None

    if inv_current is None:
        raise MissingBaselineException(
            f"No stored quantity for {record['partner_sku']}/{warehouse}/{condition} yet"
        )

    cursor = await conn.execute(
        """
        SELECT max(source_updated_at) 
        FROM inventory_change
        WHERE product_id = %s AND warehouse_code = %s AND condition_type_code = %s
            AND source <> 'webhook'
        """,
        (product_id, warehouse, condition),
    )
    row = await cursor.fetchone()
    baseline_timestamp = row[0] if row is not None else None

    if baseline_timestamp is not None and timestamp < baseline_timestamp:
        raise StaleException()

    change_qty = record["change_qty"]
    new_qty = old_qty + change_qty

    return change_qty, new_qty


async def _get_qty_from_total_qty(
    conn: AsyncConnection, record: dict, product_id: UUID, inv_current
):
    timestamp = record["event_timestamp"]
    old_qty, state_timestamp = inv_current if inv_current else (None, None)

    new_qty = record["quantity"]
    change_qty = None
    if inv_current is not None:
        if timestamp < state_timestamp:
            raise StaleException()
        if new_qty == old_qty:
            raise UnchangedException()
        change_qty = new_qty - old_qty
        return change_qty, new_qty

    # else: return the starting record["quantity"] which is also `new_qty` itself, with no changes
    return None, new_qty


async def _insert_inventory_change(
    conn: AsyncConnection,
    record: dict,
    product_id: UUID,
    inv_current,
    source: str,
    change_qty,
    new_qty,
):
    """Insert new entry to `inventory_change` table."""
    old_qty = inv_current[0] if inv_current else None
    warehouse = record["warehouse_code"]
    condition = record["condition_type_code"]
    timestamp = record["event_timestamp"]

    cursor = await conn.execute(
        """
        INSERT INTO inventory_change (
            product_id, 
            warehouse_code, 
            condition_type_code, 
            source, 
            change_reason,
            old_quantity, 
            new_quantity, 
            change_qty, 
            source_event_id, 
            source_updated_at
        ) VALUES (%s, %s, %s, %s::inventory_change_source, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (product_id, warehouse_code, condition_type_code, source_event_id) 
        DO NOTHING
        RETURNING change_id
        """,
        (
            product_id,
            warehouse,
            condition,
            source,
            record.get("change_reason"),
            old_qty,
            new_qty,
            change_qty,
            record["source_event_id"],
            timestamp,
        ),
    )

    # no row returned = duplicate
    if await cursor.fetchone() is None:
        raise DuplicateException()


async def insert_record(
    conn: AsyncConnection, record: dict, source: str
) -> InventoryStatus:
    """
    Receive record data from all 3 sources (webhook, polling, Excel).

    We have wrapped this earlier with transaction block in `receive_record`,
    so any failed operation will revert the whole process
    """

    product_id = await _get_product_id(conn, record["sku"], record["partner_sku"])
    await _lock_item(conn, record, product_id)

    warehouse = record["warehouse_code"]
    condition = record["condition_type_code"]
    timestamp = record["event_timestamp"]

    cursor = await conn.execute(
        """
        SELECT quantity, source_updated_at 
        FROM inventory_current_state
        WHERE product_id = %s AND warehouse_code = %s AND condition_type_code = %s
        """,
        (product_id, warehouse, condition),
    )
    inv_current = await cursor.fetchone()

    if inv_current is None and record.get("baseline") is not None:
        inv_current = await _init_baseline(conn, record, product_id)

    try:
        if record.get("quantity") is None:
            change_qty, new_qty = await _get_qty_from_change(
                conn, record, product_id, inv_current
            )
        else:
            change_qty, new_qty = await _get_qty_from_total_qty(
                conn, record, product_id, inv_current
            )
        await _insert_inventory_change(
            conn, record, product_id, inv_current, source, change_qty, new_qty
        )
    except StaleException:
        return InventoryStatus.STALE
    except UnchangedException:
        return InventoryStatus.UNCHANGED
    except DuplicateException:
        return InventoryStatus.DUPLICATE
    # `MissingBaselineException` will be caught at `services/webhook/__init__.py`
    # as HTTP 409 / Conflict

    # Finally, update the inventory current state (or insert new entry)
    await conn.execute(
        """
        INSERT INTO inventory_current_state
            (product_id, warehouse_code, condition_type_code, quantity, source_updated_at)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (product_id, warehouse_code, condition_type_code) DO UPDATE
        SET quantity = EXCLUDED.quantity,
            source_updated_at = GREATEST(
                inventory_current_state.source_updated_at, EXCLUDED.source_updated_at
            ),
            updated_at = NOW()
        """,
        (product_id, warehouse, condition, new_qty, timestamp),
    )
    return InventoryStatus.STORED

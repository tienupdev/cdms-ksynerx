"""The receiving point for all inventory data sources"""

from src.db import connect, insert_record
from src.domain.types import InventoryChangeSource, InventoryStatus


async def receive_record(
    records: list[dict], source: str
) -> dict[InventoryStatus, int]:
    """
    Receive record data from all 3 sources (webhook, polling, Excel).

    `conn.transaction()` specifies this a transaction (equivalent to BEGIN/COMMIT block in SQL).

    If any of the operations on any record fails, ROLLBACK it.
    """

    source = InventoryChangeSource(source).value

    # Init all inventory status increment values with 0
    result = {status: 0 for status in InventoryStatus}
    sorted_records = sorted(records, key=lambda r: r["event_timestamp"])

    # Connect to DB for execution
    async with connect() as conn:
        # Transaction block
        async with conn.transaction():
            for record in sorted_records:
                record_status = await insert_record(conn, record, source)
                if not isinstance(record_status, InventoryStatus):
                    expected_status_str = ", ".join(
                        [str(status) for status in InventoryStatus]
                    )
                    raise TypeError(
                        f"Invalid inventory status. Expected: {expected_status_str}"
                    )
                result[record_status] += 1

    return result

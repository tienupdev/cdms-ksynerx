from psycopg import AsyncConnection


async def get_inventory_change_count(conn: AsyncConnection) -> int:
    cursor = await conn.execute("""SELECT count(*) FROM inventory_change""")
    if cursor is None:
        return 0

    data = await cursor.fetchone()
    return data[0] if data is not None else 0

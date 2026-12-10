from contextlib import asynccontextmanager

import psycopg

from config import env


@asynccontextmanager
async def connect():
    conn = await psycopg.AsyncConnection.connect(
        host=env.db_host,
        port=env.db_port,
        user=env.db_user,
        password=env.db_password,
        dbname=env.db_name,
        sslmode=env.db_sslmode,
        connect_timeout=5,
    )
    async with conn:
        yield conn

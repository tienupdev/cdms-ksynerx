import asyncio
import io
import logging
from datetime import datetime
from uuid import uuid4

import httpx
import openpyxl

from config import env
from src.db import connect

HEADERS = [
    "SKU",
    "Partner SKU",
    "Warehouse Code",
    "Quantity",
    "Updated At",
    "Condition Type Code",
]

logger = logging.getLogger(__name__)


class ExcelException(Exception):
    pass


async def _get_inventories_as_rows(client: httpx.AsyncClient):
    endpoint = f"{env.vietful_base_url}/api/v1/Products/inventories"
    items = (await client.get(endpoint)).json()["items"]
    rows = [
        [
            i["sku"],
            i["partnerSKU"],
            i["warehouseCode"],
            i["physicalQty"],
            datetime.fromisoformat(i["lastUpdatedDate"]),
            i["conditionTypeCode"],
        ]
        for i in items
    ]
    return rows


def _create_excel_buffer(rows: list[list], headers=HEADERS) -> bytes:
    """Create an Excel file for testing"""
    excel = openpyxl.Workbook()
    sheet = excel.active
    if sheet is None:
        raise ExcelException()

    sheet.append(headers)
    for row in rows:
        sheet.append(row)
    buffer = io.BytesIO()
    excel.save(buffer)
    return buffer.getvalue()


async def _upload_test_excel(client: httpx.AsyncClient, buffer: bytes):
    endpoint = f"http://localhost:{env.server_port}/api/v1/Excel/upload"
    return await client.post(
        endpoint,
        files={
            "file": (
                "test_excel.xlsx",
                buffer,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )


async def _get_count_history(client: httpx.AsyncClient):
    endpoint = f"http://localhost:{env.server_port}/api/v1/Test/change-count"
    response = await client.get(endpoint)
    response.raise_for_status()
    return response.json()["count"]


async def _get_item_change_count(partner_sku: str):
    """Count one item's changes only as webhooks add other rows during the test"""
    async with connect() as conn:
        cursor = await conn.execute(
            "SELECT count(*) FROM inventory_change JOIN product USING (product_id) "
            "WHERE partner_sku = %s",
            (partner_sku,),
        )
        row = await cursor.fetchone()
        assert row is not None
        return row[0]


"""Excel test cases"""


async def test_concurrency():
    run = uuid4().hex[:8]  # new SKUs each run, as the database keeps old rows
    content = _create_excel_buffer(
        [
            [
                f"SKU-{run}",
                f"PSKU-{run}",
                "WH-HCM",
                10,
                datetime(2026, 12, 12, 9, 0, 0),
                "SELLABLE",
            ]
        ]
    )

    async with httpx.AsyncClient(timeout=20) as c:
        results = await asyncio.gather(
            *[_upload_test_excel(c, content) for _ in range(20)]
        )
        assert all(r.status_code == 200 for r in results)
        assert await _get_item_change_count(f"PSKU-{run}") == 1


async def test_spike_upload_50_files():
    run = uuid4().hex[:8]
    files = [
        _create_excel_buffer(
            [
                [
                    f"SKU-{run}-{i}",
                    f"PSKU-{run}-{i}",
                    "WH-HCM",
                    i,
                    datetime(2026, 12, 12, 9, 0, 0),
                    "SELLABLE",
                ]
            ]
        )
        for i in range(50)
    ]
    sem = asyncio.Semaphore(10)  # "10 at a time"

    async def upload_one(c, content):
        async with sem:
            return await _upload_test_excel(c, content)

    async with httpx.AsyncClient(timeout=60) as c:
        before = await _get_count_history(c)
        results = await asyncio.gather(*[upload_one(c, f) for f in files])
        assert all(r.status_code == 200 for r in results)

        assert await _get_count_history(c) - before == 50

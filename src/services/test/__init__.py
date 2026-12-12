import json
import logging

from src.api._exceptions import BadRequestException, ConflictException
from src.db import connect
from src.db import (
    get_inventory_change_count as _get_inventory_change_count,
)
from src.domain.types import InventoryEvent
from src.domain.utils import to_utc
from src.services.record_receiver import receive_record

logger = logging.getLogger(__name__)


async def get_inventory_change_count():
    async with connect() as conn:
        return await _get_inventory_change_count(conn)

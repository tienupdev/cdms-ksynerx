import asyncio
import logging

import httpx

logger = logging.getLogger(__name__)


class WebhookSender:
    def __init__(self, http: httpx.AsyncClient, url: str, attempts: int = 5):
        self._http = http
        self._url = url
        self._attempts = attempts

    async def send(self, event: dict) -> bool:
        """Retry for a given attempt limit, 10 sec between failed attempts"""
        for _ in range(self._attempts):
            try:
                response = await self._http.post(self._url, json=event)

                # the only successful path resolves here
                if response.is_success:
                    logger.info("Event %s sent OK", event["id"])
                    return True

                # status code != 2xx
                logger.warning(
                    "Event %s returns HTTP %s", event["id"], response.status_code
                )

            except httpx.HTTPError as e:
                logger.warning("Event %s failed: %s", event["id"], str(e))

            await asyncio.sleep(10)

        # attempt limit
        logger.error(
            "Event %s has reached %s attempt limit", event["id"], self._attempts
        )
        return False

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
import httpx

logger = logging.getLogger(__name__)


class ProzorroAPIClient:
    """
    Асинхронний клієнт для інтеграції з відкритим REST API Prozorro (v2.5).
    Реалізує:
    - курсорну пагінацію через параметр offset;
    - обмеження паралельності запитів (asyncio.Semaphore);
    - стратегію повторних спроб (exponential backoff) при кодах HTTP 429/5xx;
    - безпечну нормалізацію JSON-структур стандарту OCDS.
    """

    BASE_URL = "https://public.api.openprocurement.org/api/2.5/tenders"
    WEB_URL_TEMPLATE = "https://prozorro.gov.ua/tender/{tender_ua_id}"

    def __init__(self, max_concurrency: int = 8, max_retries: int = 3, timeout: float = 15.0):
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.max_retries = max_retries
        self.timeout = timeout

    async def _request_json(
        self, client: httpx.AsyncClient, url: str, params: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """Виконує GET-запит із повторними спробами при помилках 429/5xx та мережевих збоях."""
        for attempt in range(1, self.max_retries + 1):
            try:
                async with self.semaphore:
                    response = await client.get(url, params=params, timeout=self.timeout)

                if response.status_code == 200:
                    return response.json()

                if response.status_code in (429, 500, 502, 503, 504):
                    wait_seconds = 1.5 * (2 ** (attempt - 1))
                    logger.warning(
                        f"[Prozorro API] Отримано HTTP {response.status_code} для {url}. "
                        f"Повтор через {wait_seconds:.1f} с (спроба {attempt}/{self.max_retries})"
                    )
                    await asyncio.sleep(wait_seconds)
                    continue

                logger.error(f"[Prozorro API] Неочікуваний статус {response.status_code} для {url}")
                return None

            except (httpx.TimeoutException, httpx.RequestError) as exc:
                wait_seconds = 1.5 * (2 ** (attempt - 1))
                logger.warning(
                    f"[Prozorro API] Мережева помилка ({exc}). "
                    f"Повтор через {wait_seconds:.1f} с (спроба {attempt}/{self.max_retries})"
                )
                await asyncio.sleep(wait_seconds)

        return None

    @staticmethod
    def _parse_iso_datetime(value: Optional[str]) -> datetime:
        if not value:
            return datetime.now(timezone.utc)
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return datetime.now(timezone.utc)

    @classmethod
    def normalize_tender(cls, raw_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Безпечний розбір JSON-документа Prozorro (OCDS) у плоску структуру для БД."""
        tender_id = raw_data.get("id")
        if not tender_id:
            return None

        tender_ua_id = raw_data.get("tenderID") or tender_id
        title = (raw_data.get("title") or "Без назви").strip()
        status = raw_data.get("status") or "unknown"

        value_obj = raw_data.get("value") or {}
        raw_amount = value_obj.get("amount")
        amount = float(raw_amount) if raw_amount is not None else None
        currency = value_obj.get("currency") or "UAH"

        procuring_entity_obj = raw_data.get("procuringEntity") or {}
        procuring_entity = procuring_entity_obj.get("name")

        cpv_code = None
        items = raw_data.get("items") or []
        if isinstance(items, list) and items:
            first_item = items[0] if isinstance(items[0], dict) else {}
            classification = first_item.get("classification") or {}
            cpv_code = classification.get("id")

        date_modified = cls._parse_iso_datetime(raw_data.get("dateModified"))
        tender_url = cls.WEB_URL_TEMPLATE.format(tender_ua_id=tender_ua_id)

        return {
            "tender_id": tender_id,
            "tender_ua_id": tender_ua_id,
            "title": title,
            "status": status,
            "amount": amount,
            "currency": currency,
            "procuring_entity": procuring_entity,
            "cpv_code": cpv_code,
            "date_modified": date_modified,
            "tender_url": tender_url,
        }

    async def fetch_recent_tenders(
        self, offset: Optional[str] = None, limit: int = 30
    ) -> Tuple[List[Dict[str, Any]], Optional[str]]:
        """
        Завантажує стрічку тендерів та асинхронно отримує деталі кожної закупівлі.
        При першому запуску (offset=None) отримує найновіші записи з параметром descending=1.
        """
        params: Dict[str, Any] = {"limit": limit}
        if offset:
            params["offset"] = offset
        else:
            params["descending"] = 1

        headers = {"Accept": "application/json", "User-Agent": "ProzorroMonitor-DTEU/1.0"}

        async with httpx.AsyncClient(headers=headers) as client:
            feed_payload = await self._request_json(client, self.BASE_URL, params=params)
            if not feed_payload:
                return [], offset

            feed_items = feed_payload.get("data") or []
            next_offset = (feed_payload.get("next_page") or {}).get("offset") or offset

            # При першому запуску (descending=1) фіксуємо часову мітку найновішого тендера,
            # щоб подальші запити виконували інкрементальну синхронізацію вперед.
            if not offset and feed_items:
                newest_date = feed_items[0].get("dateModified")
                if newest_date:
                    next_offset = newest_date

            detail_tasks = [
                self._request_json(client, f"{self.BASE_URL}/{item['id']}")
                for item in feed_items
                if item.get("id")
            ]
            detail_responses = await asyncio.gather(*detail_tasks)

            normalized: List[Dict[str, Any]] = []
            for resp in detail_responses:
                if resp and isinstance(resp.get("data"), dict):
                    parsed = self.normalize_tender(resp["data"])
                    if parsed:
                        normalized.append(parsed)

            logger.info(f"[Prozorro API] Успішно отримано та нормалізовано тендерів: {len(normalized)}")
            return normalized, next_offset
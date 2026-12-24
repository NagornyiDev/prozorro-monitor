import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, Any

from sqlalchemy import select
from sqlalchemy.orm import joinedload
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.celery_app import celery_app
from app.core.database import async_session_maker
from app.models.domain import SearchTask, Tender, SyncState, TenderNotification
from app.services.prozorro_client import ProzorroAPIClient
from app.services.telegram import send_tender_alert

logger = logging.getLogger(__name__)


def tender_matches_task(tender: Dict[str, Any], task: SearchTask) -> bool:
    """Перевіряє відповідність закупівлі критеріям правила моніторингу."""
    if task.status_filter and tender.get("status") != task.status_filter:
        return False

    if task.cpv_code:
        t_cpv = tender.get("cpv_code") or ""
        if not t_cpv.startswith(task.cpv_code.strip()):
            return False

    amount = tender.get("amount")
    if task.min_budget is not None:
        if amount is None or amount < task.min_budget:
            return False
    if task.max_budget is not None:
        if amount is None or amount > task.max_budget:
            return False

    if task.keywords:
        words = [w.strip().lower() for w in task.keywords.split(",") if w.strip()]
        haystack = f"{tender.get('title', '')} {tender.get('procuring_entity', '')}".lower()
        if words and not any(word in haystack for word in words):
            return False

    return True


async def sync_prozorro_and_notify(limit: int = 30) -> Dict[str, Any]:
    """
    Основний цикл інкрементальної синхронізації з відкритим API Prozorro:
    1) зчитування збереженого курсору offset;
    2) завантаження та нормалізація даних закупівель;
    3) ідемпотентний запис (upsert) у PostgreSQL;
    4) оновлення стану курсору та розсилка сповіщень у Telegram.
    """
    client = ProzorroAPIClient(max_concurrency=8)

    async with async_session_maker() as session:
        state_res = await session.execute(
            select(SyncState).where(SyncState.source == "prozorro")
        )
        sync_state = state_res.scalar_one_or_none()
        current_offset = sync_state.next_offset if sync_state else None

        tenders, new_offset = await client.fetch_recent_tenders(
            offset=current_offset, limit=limit
        )

        saved_count = 0
        for item in tenders:
            stmt = pg_insert(Tender).values(**item)
            stmt = stmt.on_conflict_do_update(
                index_elements=["tender_id"],
                set_={
                    "title": stmt.excluded.title,
                    "status": stmt.excluded.status,
                    "amount": stmt.excluded.amount,
                    "currency": stmt.excluded.currency,
                    "procuring_entity": stmt.excluded.procuring_entity,
                    "cpv_code": stmt.excluded.cpv_code,
                    "date_modified": stmt.excluded.date_modified,
                    "tender_url": stmt.excluded.tender_url,
                },
            )
            await session.execute(stmt)
            saved_count += 1

        now = datetime.now(timezone.utc)
        if not sync_state:
            sync_state = SyncState(
                source="prozorro",
                next_offset=new_offset,
                last_sync_at=now,
                total_synced=saved_count,
            )
            session.add(sync_state)
        else:
            if new_offset:
                sync_state.next_offset = new_offset
            sync_state.last_sync_at = now
            sync_state.total_synced = (sync_state.total_synced or 0) + saved_count

        await session.commit()

        # Перевірка збігів з активними правилами користувачів
        notifications_sent = 0
        if tenders:
            tasks_res = await session.execute(
                select(SearchTask)
                .options(joinedload(SearchTask.owner))
                .where(SearchTask.is_active == True)
            )
            active_tasks = tasks_res.scalars().all()

            for task in active_tasks:
                task.last_checked = now
                owner = task.owner
                if not owner or not owner.telegram_chat_id:
                    continue

                for tender in tenders:
                    if not tender_matches_task(tender, task):
                        continue

                    exists_res = await session.execute(
                        select(TenderNotification.id).where(
                            TenderNotification.task_id == task.id,
                            TenderNotification.tender_id == tender["tender_id"],
                        )
                    )
                    if exists_res.scalar_one_or_none():
                        continue

                    await send_tender_alert(owner.telegram_chat_id, tender, task.title)
                    session.add(
                        TenderNotification(task_id=task.id, tender_id=tender["tender_id"])
                    )
                    notifications_sent += 1

            await session.commit()

    return {
        "status": "ok",
        "fetched": len(tenders),
        "saved_or_updated": saved_count,
        "notifications_sent": notifications_sent,
        "next_offset": new_offset,
    }


@celery_app.task(name="sync_prozorro_tenders")
def sync_prozorro_tenders_task():
    """Фонова Celery-задача для періодичного моніторингу Prozorro."""
    logger.info("Запуск фонової синхронізації з відкритим API Prozorro...")
    return asyncio.run(sync_prozorro_and_notify(limit=30))
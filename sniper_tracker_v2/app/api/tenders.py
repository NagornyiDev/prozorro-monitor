from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func

from app.core.database import get_async_session
from app.models.domain import Tender, SyncState
from app.schemas.task import TenderResponse
from app.tasks.scraper_tasks import sync_prozorro_and_notify

router = APIRouter(prefix="/tenders", tags=["Закупівлі Prozorro"])


@router.get("/", response_model=List[TenderResponse])
async def list_tenders(
    q: Optional[str] = Query(None, description="Пошук за назвою закупівлі або найменуванням замовника"),
    status: Optional[str] = Query(None, description="Статус тендера (наприклад, active.tendering)"),
    cpv_code: Optional[str] = Query(None, description="Префікс коду ДК 021:2015 (CPV)"),
    min_budget: Optional[float] = Query(None, ge=0, description="Мінімальна очікувана вартість"),
    max_budget: Optional[float] = Query(None, ge=0, description="Максимальна очікувана вартість"),
    limit: int = Query(50, ge=1, le=200, description="Кількість записів на сторінку"),
    offset: int = Query(0, ge=0, description="Зсув для пагінації"),
    db: AsyncSession = Depends(get_async_session),
):
    """Отримання відфільтрованого списку публічних закупівель із локальної БД."""
    stmt = select(Tender)

    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            Tender.title.ilike(pattern) | Tender.procuring_entity.ilike(pattern)
        )
    if status:
        stmt = stmt.where(Tender.status == status.strip())
    if cpv_code:
        stmt = stmt.where(Tender.cpv_code.ilike(f"{cpv_code.strip()}%"))
    if min_budget is not None:
        stmt = stmt.where(Tender.amount >= min_budget)
    if max_budget is not None:
        stmt = stmt.where(Tender.amount <= max_budget)

    stmt = stmt.order_by(desc(Tender.date_modified)).limit(limit).offset(offset)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/stats")
async def get_monitoring_stats(db: AsyncSession = Depends(get_async_session)):
    """Отримання статистики роботи модуля інтеграції та стану курсору offset."""
    total_tenders = (await db.execute(select(func.count(Tender.id)))).scalar() or 0
    sync_state = (
        await db.execute(select(SyncState).where(SyncState.source == "prozorro"))
    ).scalar_one_or_none()

    return {
        "total_tenders_in_db": total_tenders,
        "last_sync_at": sync_state.last_sync_at if sync_state else None,
        "current_offset": sync_state.next_offset if sync_state else None,
        "total_synced_records": sync_state.total_synced if sync_state else 0,
    }


@router.post("/sync")
async def trigger_manual_sync(
    limit: int = Query(30, ge=5, le=100, description="Кількість тендерів для завантаження за один запит")
):
    """Примусовий запуск синхронізації з відкритим REST API Prozorro."""
    result = await sync_prozorro_and_notify(limit=limit)
    return result
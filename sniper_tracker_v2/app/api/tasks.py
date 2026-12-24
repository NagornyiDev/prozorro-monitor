from typing import List
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_async_session
from app.models.domain import SearchTask, User
from app.schemas.task import TaskCreate, TaskResponse
from app.api.deps import get_current_user

router = APIRouter(prefix="/tasks", tags=["Правила моніторингу"])


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_in: TaskCreate,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """Створення нового правила автоматичного моніторингу закупівель."""
    user_result = await db.execute(select(User).where(User.id == current_user.id))
    fresh_user = user_result.scalar_one()

    is_pro = fresh_user.is_premium or (fresh_user.plan_id is not None and fresh_user.plan_id > 1)
    max_tasks = 10 if is_pro else 3
    interval = 5 if is_pro else 15

    tasks_result = await db.execute(
        select(SearchTask.id).where(SearchTask.user_id == fresh_user.id)
    )
    current_task_count = len(tasks_result.scalars().all())

    if current_task_count >= max_tasks:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Досягнуто ліміт правил моніторингу ({current_task_count}/{max_tasks}).",
        )

    new_task = SearchTask(
        user_id=fresh_user.id,
        title=task_in.title,
        keywords=task_in.keywords,
        cpv_code=task_in.cpv_code,
        status_filter=task_in.status_filter,
        min_budget=task_in.min_budget,
        max_budget=task_in.max_budget,
        check_interval_minutes=interval,
    )

    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)

    return new_task


@router.get("/", response_model=List[TaskResponse])
async def get_tasks(
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """Отримання переліку активних правил моніторингу поточного користувача."""
    result = await db.execute(
        select(SearchTask).where(SearchTask.user_id == current_user.id)
    )
    return result.scalars().all()


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """Видалення правила моніторингу за ідентифікатором."""
    query = select(SearchTask).where(
        SearchTask.id == task_id,
        SearchTask.user_id == current_user.id,
    )
    result = await db.execute(query)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Правило моніторингу не знайдено або відсутні права на його видалення.",
        )

    await db.delete(task)
    await db.commit()
    return None
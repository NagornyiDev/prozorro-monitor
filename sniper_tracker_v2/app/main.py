import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.future import select

from app.core.database import async_session_maker, engine
from app.models.domain import Base, SubscriptionPlan
from app.api.users import router as users_router
from app.api.tasks import router as tasks_router
from app.api.tenders import router as tenders_router
from app.services.telegram import set_telegram_webhook, process_telegram_update

IS_PRODUCTION = os.getenv("ENVIRONMENT") == "production"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Автоматичне створення таблиць бази даних при першому запуску
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_maker() as session:
        result_free = await session.execute(
            select(SubscriptionPlan).where(SubscriptionPlan.name == "Free")
        )
        if not result_free.scalars().first():
            session.add(
                SubscriptionPlan(name="Free", price=0, max_active_tasks=3, check_interval_minutes=15)
            )

        result_pro = await session.execute(
            select(SubscriptionPlan).where(SubscriptionPlan.name == "Pro")
        )
        if not result_pro.scalars().first():
            session.add(
                SubscriptionPlan(name="Pro", price=149, max_active_tasks=10, check_interval_minutes=5)
            )

        await session.commit()

    await set_telegram_webhook()
    yield


app = FastAPI(
    title="Prozorro Monitor API",
    description="Програмна компонента моніторингу публічних закупівель на основі інтеграції з відкритим API Prozorro",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None if IS_PRODUCTION else "/docs",
    redoc_url=None if IS_PRODUCTION else "/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users_router)
app.include_router(tasks_router)
app.include_router(tenders_router)


@app.get("/", tags=["Система"])
async def root():
    return {
        "message": "Програмна компонента моніторингу публічних закупівель Prozorro Monitor активна",
        "docs": "/docs",
    }


@app.post("/webhook/telegram", include_in_schema=False)
async def telegram_webhook(request: Request):
    """Приймач вхідних оновлень від Telegram Bot API."""
    update_data = await request.json()
    await process_telegram_update(update_data)
    return {"status": "ok"}
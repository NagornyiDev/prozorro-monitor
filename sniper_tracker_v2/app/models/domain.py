from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    String, Text, BigInteger, Boolean, Integer, ForeignKey,
    DateTime, Numeric, UniqueConstraint, func
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class SubscriptionPlan(Base):
    """Тарифний план користувача."""
    __tablename__ = "subscription_plans"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    price: Mapped[int] = mapped_column(Integer, default=0)
    max_active_tasks: Mapped[int] = mapped_column(Integer, default=3)
    max_sources: Mapped[int] = mapped_column(Integer, default=1)
    check_interval_minutes: Mapped[int] = mapped_column(Integer, default=15)

    users: Mapped[List["User"]] = relationship(back_populates="plan")


class User(Base):
    """Обліковий запис користувача системи моніторингу."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    telegram_chat_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    telegram_connect_token: Mapped[Optional[str]] = mapped_column(String(100), unique=True, index=True, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    premium_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    plan_id: Mapped[Optional[int]] = mapped_column(ForeignKey("subscription_plans.id"), nullable=True)
    plan: Mapped[Optional["SubscriptionPlan"]] = relationship(back_populates="users")

    tasks: Mapped[List["SearchTask"]] = relationship(back_populates="owner", cascade="all, delete-orphan")
    payments: Mapped[List["Payment"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class SearchTask(Base):
    """Правило моніторингу публічних закупівель користувача."""
    __tablename__ = "search_tasks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    title: Mapped[str] = mapped_column(String(150), nullable=False)
    keywords: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    cpv_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    status_filter: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    min_budget: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    max_budget: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)

    check_interval_minutes: Mapped[int] = mapped_column(Integer, default=10)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    last_checked: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    owner: Mapped["User"] = relationship(back_populates="tasks")
    notifications: Mapped[List["TenderNotification"]] = relationship(
        back_populates="task", cascade="all, delete-orphan"
    )


class Tender(Base):
    """Кешований запис про публічну закупівлю з відкритого API Prozorro."""
    __tablename__ = "tenders"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    tender_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    tender_ua_id: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True)
    amount: Mapped[Optional[float]] = mapped_column(Numeric(15, 2), index=True, nullable=True)
    currency: Mapped[str] = mapped_column(String(10), default="UAH", nullable=False)
    procuring_entity: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cpv_code: Mapped[Optional[str]] = mapped_column(String(32), index=True, nullable=True)
    date_modified: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    tender_url: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class SyncState(Base):
    """Зберігання курсору offset для інкрементальної синхронізації з API Prozorro."""
    __tablename__ = "sync_state"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(50), unique=True, default="prozorro")
    next_offset: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    last_sync_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    total_synced: Mapped[int] = mapped_column(Integer, default=0)


class TenderNotification(Base):
    """Журнал надісланих сповіщень для запобігання дублюванню."""
    __tablename__ = "tender_notifications"
    __table_args__ = (UniqueConstraint("task_id", "tender_id", name="uq_task_tender"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("search_tasks.id"), nullable=False)
    tender_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    task: Mapped["SearchTask"] = relationship(back_populates="notifications")


class Payment(Base):
    """Історія платежів користувача."""
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    payment_intent_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="payments")
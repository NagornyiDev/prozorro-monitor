from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional


class TaskBase(BaseModel):
    title: str = Field(..., examples=["Моніторинг комп'ютерної техніки"])
    keywords: Optional[str] = Field(None, examples=["ноутбук, сервер, комп'ютер"])
    cpv_code: Optional[str] = Field(None, examples=["30200000-1"])
    status_filter: Optional[str] = Field(None, examples=["active.tendering"])
    min_budget: Optional[int] = Field(None, examples=[50000])
    max_budget: Optional[int] = Field(None, examples=[5000000])


class TaskCreate(TaskBase):
    pass


class TaskResponse(TaskBase):
    id: int
    user_id: int
    check_interval_minutes: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TenderResponse(BaseModel):
    id: int
    tender_id: str
    tender_ua_id: Optional[str] = None
    title: str
    status: Optional[str] = None
    amount: Optional[float] = None
    currency: str
    procuring_entity: Optional[str] = None
    cpv_code: Optional[str] = None
    date_modified: datetime
    tender_url: str

    model_config = ConfigDict(from_attributes=True)
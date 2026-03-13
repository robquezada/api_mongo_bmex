from typing import Optional
from beanie import Document
from pydantic import BaseModel
from datetime import datetime


class RelatedEntity(BaseModel):
    type: str  # "portfolio", "budget", "goal", "event"
    id: str


class Notification(Document):
    userId: str
    type: str  # "portfolio_alert", "budget_alert", "calendar_reminder", "market_update", "system"
    title: str
    message: str
    priority: str  # "low", "medium", "high", "urgent"
    isRead: bool
    actionRequired: bool
    actionUrl: Optional[str] = None
    relatedEntity: Optional[RelatedEntity] = None
    scheduledFor: Optional[datetime] = None
    sentAt: Optional[datetime] = None
    readAt: Optional[datetime] = None
    createdAt: datetime = datetime.utcnow()

    class Settings:
        name = "notifications"



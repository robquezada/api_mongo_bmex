from beanie import Document
from datetime import datetime
from typing import Optional, List
from recurrence_pattern_class import RecurrencePattern
from related_entity_class import RelatedEntity

class CalendarEvent(Document):
    userId: str
    title: str
    description: Optional[str] = None
    type: str  # "payment", "report", "meeting", "deadline", "reminder"
    date: datetime
    endDate: Optional[datetime] = None  # for multi-day events
    amount: Optional[float] = None  # for payment events
    priority: Optional[str] = "medium"  # "low", "medium", "high"
    alertEnabled: bool = False
    alertDays: Optional[int] = None  # days before to alert
    isCompleted: bool = False
    isRecurring: bool = False
    recurrencePattern: Optional[RecurrencePattern] = None
    relatedEntity: Optional[RelatedEntity] = None
    attendees: Optional[List[str]] = []  # email addresses
    location: Optional[str] = None
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None

    class Settings:
        name = "calendar_events"

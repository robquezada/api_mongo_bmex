from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class RecurrencePattern(BaseModel):
    frequency: str  # "daily", "weekly", "monthly", "yearly"
    interval: int  # every N frequency units
    endDate: Optional[datetime] = None
    daysOfWeek: Optional[List[int]] = None # for weekly: [1,2,3,4,5] = weekdays
    dayOfMonth: Optional[int] = None # for monthly

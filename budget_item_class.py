from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BudgetItem(BaseModel):
    description: str
    amount: float
    spent: float
    period: str  # "monthly", "yearly"
    isActive: bool
    isRecurring: bool
    frequency: str  # "weekly", "monthly", "yearly"
    lastUpdated: Optional[datetime] = None

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BudgetAlert(BaseModel):
    category: str
    percentage: float
    severity: str  # "warning", "error"
    message: str
    date: Optional[datetime] = None

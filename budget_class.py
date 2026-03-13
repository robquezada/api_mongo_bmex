from beanie import Document
from typing import List, Optional
from datetime import datetime
from budget_category_class import BudgetCategory
from budget_alert_class import BudgetAlert

class Budget(Document):
    userId: str
    name: str # "Monthly Budget 2025"
    period: str # "monthly", "yearly"
    year: int
    month: Optional[int] = None # for monthly budgets
    categories: List[BudgetCategory] = []
    totalBudget: float
    totalSpent: float
    totalPlanned: float
    alerts: List[BudgetAlert] = []
    isActive: bool
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None

    class Settings:
        name = "budgets"

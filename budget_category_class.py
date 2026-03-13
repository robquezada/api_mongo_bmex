from pydantic import BaseModel
from typing import List, Optional
from budget_item_class import BudgetItem

class BudgetCategory(BaseModel):
    name: str
    icon: str
    color: str
    budgetLimit: float
    totalSpent: float
    plannedAmount: float
    items: List[BudgetItem] = []

from beanie import Document
from datetime import datetime
from typing import Optional, List
from receipt_class import Receipt

class Expense(Document):
    userId: str
    budgetId: Optional[str] = None
    categoryId: Optional[str] = None
    description: str
    amount: float
    category: Optional[str] = None # Name of category if not using ID, or denormalized
    subcategory: Optional[str] = None
    date: datetime
    paymentMethod: Optional[str] = None # "cash", "credit_card", "debit_card", "check"
    vendor: Optional[str] = None
    location: Optional[str] = None
    isRecurring: bool = False
    frequency: Optional[str] = None # "weekly", "monthly", "yearly"
    isPlanned: bool = False
    tags: Optional[List[str]] = []
    receipt: Optional[Receipt] = None
    notes: Optional[str] = None
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None

    class Settings:
        name = "expenses"

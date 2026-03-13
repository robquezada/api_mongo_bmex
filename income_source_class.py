from typing import Optional
from beanie import Document
from pydantic import BaseModel
from datetime import datetime

class AccountInfo(BaseModel):
    accountNumber: Optional[str] = None
    routingNumber: Optional[str] = None
    bankName: Optional[str] = None

class TaxInfo(BaseModel):
    w2: bool = False
    form1099: bool = False
    taxCategory: Optional[str] = None

class IncomeSource(Document):
    userId: str
    name: str
    type: str  # "salary", "business", "investment", "rental", "pension", "other"
    frequency: str  # "weekly", "biweekly", "monthly", "quarterly", "annually"
    amount: float
    currency: str
    startDate: datetime
    endDate: Optional[datetime] = None
    isActive: bool = True
    isTaxable: bool = False
    description: Optional[str] = None
    employer: Optional[str] = None  # for salary
    accountInfo: Optional[AccountInfo] = None
    taxInfo: Optional[TaxInfo] = None
    createdAt: datetime = datetime.utcnow()
    updatedAt: datetime = datetime.utcnow()

    class Settings:
        name = "income_sources"

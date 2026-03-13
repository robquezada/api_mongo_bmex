from beanie import Document
from datetime import date, datetime
from typing import Optional

class Portfolio(Document):
    name: str
    type: str
    email: str
    symbol: str
    custodian: str
    quantity: float
    marketPrice: float
    valuation: float
    cost: float
    isActive: bool
    currency: Optional[str] = None
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None

    class Settings:
        name = "portfolio"  # Collection name in MongoDB


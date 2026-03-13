from beanie import Document
from datetime import date, datetime
from typing import Optional

class Symbol(Document):
    ticker: str
    type: str
    market: str
    marketPrice: float
    currency: Optional[str] = None
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None

    class Settings:
        name = "symbol"  # Collection name in MongoDB


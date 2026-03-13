from beanie import Document
from datetime import date, datetime
from typing import Optional

class Precio(Document):
    symbol: str
    tradeDate: date
    open: float
    high: float
    low: float
    close: float
    volume: int
    dividends: float
    split: float
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None

    class Settings:
        name = "precio"  # Collection name in MongoDB


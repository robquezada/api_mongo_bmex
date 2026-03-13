from typing import Optional
from beanie import Document
from datetime import datetime


class Transaction(Document):
    userId: str
    portfolioId: str
    type: str  # "buy", "sell", "deposit", "withdrawal", "dividend", "split", "transfer"
    symbol: str
    quantity: float
    price: float
    amount: float  # total transaction amount
    fees: float
    date: datetime
    description: Optional[str] = None
    category: Optional[str] = None  # for cash transactions
    isReconciled: bool
    relatedTransactionId: Optional[str] = None  # for transfers
    createdAt: datetime = datetime.utcnow()
    updatedAt: datetime = datetime.utcnow()

    class Settings:
        name = "transactions"



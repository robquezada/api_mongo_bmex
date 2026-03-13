from beanie import Document
from datetime import date, datetime
from typing import Optional

class Clasificacion(Document):
    portfolio_name: str
    type: str
    email: str
    equities_pct: float
    debt_pct: float
    crypto_pct: float
    derivatives_pct: float
    other_pct   : float
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None

    class Settings:
        name = "clasificacion"  # Collection name in MongoDB


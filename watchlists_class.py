from typing import List
from beanie import Document
from pydantic import BaseModel
from datetime import datetime


class WatchlistSymbol(BaseModel):
    symbol: str
    name: str
    sector: str
    currentPrice: float
    change: float
    changePercent: float
    volume: float
    marketCap: float
    peRatio: float
    dividendYield: float
    week52High: float
    week52Low: float
    week52Change: float
    week52ChangePercent: float
    trend: str  # "bullish", "bearish", "neutral"
    volatility: str  # "low", "medium", "high"
    isFavorite: bool
    alertPrice: float
    notes: str
    addedDate: datetime
    lastUpdated: datetime


class Watchlist(Document):
    userId: str
    name: str  # "My Watchlist", "Tech Stocks", etc.
    symbols: List[WatchlistSymbol] = []
    isDefault: bool
    createdAt: datetime = datetime.utcnow()
    updatedAt: datetime = datetime.utcnow()

    class Settings:
        name = "watchlists"



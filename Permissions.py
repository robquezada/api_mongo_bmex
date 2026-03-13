from beanie import Document
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel

class Permissions(BaseModel):
    viewPortfolio: bool
    viewTransactions: bool
    viewGoals: bool
    viewBudget: bool
    makeRecommendations: bool

    class Settings:
        name = "permissions"  # Collection name in MongoDB

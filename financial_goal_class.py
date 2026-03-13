from typing import List, Optional
from beanie import Document
from pydantic import BaseModel
from datetime import datetime

class Milestone(BaseModel):
    amount: float
    date: datetime
    description: str
    isCompleted: bool = False

class Allocation(BaseModel):
    stocks: float
    bonds: float
    cash: float

class GoalStrategy(BaseModel):
    riskLevel: str
    recommendedAllocation: Allocation

class GoalProgress(BaseModel):
    percentage: float
    monthsRemaining: float
    onTrack: bool

class FinancialGoal(Document):
    userId: str
    name: str
    type: str # "retirement", "emergency", "education", "home", "vacation", "car", "other"
    targetAmount: float
    currentAmount: float
    targetDate: datetime
    priority: str # "high", "medium", "low"
    monthlyContribution: float
    description: str
    isCompleted: bool = False
    linkedAccounts: List[str] = [] # portfolio IDs contributing to this goal
    milestones: List[Milestone] = []
    strategy: Optional[GoalStrategy] = None
    progress: Optional[GoalProgress] = None
    createdAt: datetime = datetime.utcnow()
    updatedAt: datetime = datetime.utcnow()

    class Settings:
        name = "financial_goals"

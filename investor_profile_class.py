from typing import List, Optional
from beanie import Document
from pydantic import BaseModel
from datetime import datetime

class RiskTolerance(BaseModel):
    level: int  # 1-10 scale
    description: str
    lastAssessment: datetime

class InvestmentPreferences(BaseModel):
    themes: List[str] = []  # ["ESG Investing", "Technology Innovation", etc.]
    sectors: List[str] = []  # ["Technology", "Healthcare", etc.]
    industries: List[str] = []  # ["Software", "Biotechnology", etc.]
    excludedSectors: List[str] = []  # ["Tobacco", "Gambling", etc.]
    geographicPreferences: List[str] = []  # ["US", "International", etc.]
    minimumESGRating: Optional[float] = None

class FinancialInfo(BaseModel):
    annualIncome: float
    netWorth: float
    investmentExperience: str  # "Beginner", "Intermediate", "Advanced", "Expert"
    investmentHorizon: str  # "Short", "Medium", "Long"
    liquidityNeeds: str  # "Low", "Medium", "High"

class InvestorProfile(Document):
    userId: str  # reference to users
    investorType: str  # "Conservative", "Moderate", "Aggressive", "Balanced"
    riskTolerance: RiskTolerance
    investmentPreferences: InvestmentPreferences
    financialInfo: FinancialInfo
    createdAt: datetime = datetime.utcnow()
    updatedAt: datetime = datetime.utcnow()

    class Settings:
        name = "investor_profiles"


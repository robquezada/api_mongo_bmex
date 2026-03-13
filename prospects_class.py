from typing import List, Optional
from beanie import Document
from pydantic import BaseModel
from datetime import datetime


class Address(BaseModel):
    street: str
    city: str
    state: str
    zipCode: str
    country: str


class PersonalInfo(BaseModel):
    firstName: str
    lastName: str
    email: str
    phone: str
    company: Optional[str] = None
    position: Optional[str] = None
    address: Optional[Address] = None


class ProspectFinancialInfo(BaseModel):
    estimatedAssets: float
    currentAdvisor: Optional[str] = None
    annualIncome: float
    investmentExperience: str


class ProspectData(BaseModel):
    source: str  # "referral", "website", etc.
    stage: str  # "lead", "qualified", "proposal", ...
    priority: str  # "low", "medium", "high", "critical"
    probability: float  # 0-100%
    expectedCloseDate: Optional[datetime] = None
    lastContact: Optional[datetime] = None
    nextAction: Optional[str] = None
    temperature: str  # "cold", "warm", "hot"


class Demographics(BaseModel):
    ageRange: Optional[str] = None
    income: Optional[str] = None
    investmentExperience: Optional[str] = None
    riskTolerance: Optional[str] = None


class Activity(BaseModel):
    type: str  # "call", "email", "meeting", etc.
    description: str
    date: datetime
    outcome: Optional[str] = None
    nextSteps: Optional[str] = None


class ProspectDocument(BaseModel):
    name: str
    type: str  # "proposal", "presentation", ...
    url: str
    date: datetime
    status: str  # "sent", "viewed", "signed", "pending"


class Prospect(Document):
    advisorId: str
    personalInfo: PersonalInfo
    financialInfo: ProspectFinancialInfo
    prospectData: ProspectData
    demographics: Optional[Demographics] = None
    interests: List[str] = []
    notes: List[str] = []
    activities: List[Activity] = []
    documents: List[ProspectDocument] = []
    tags: List[str] = []
    createdAt: datetime = datetime.utcnow()
    updatedAt: datetime = datetime.utcnow()

    class Settings:
        name = "prospects"



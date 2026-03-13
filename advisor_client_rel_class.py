from beanie import Document
from datetime import date, datetime
from typing import Optional
from Permissions import Permissions
from FeeStructure import FeeStructure

class AdvisorClientRel(Document):
    advisorId: str
    clientId: str
    status: str  # "active", "pending", "terminated"
    relationshipType: str  # "primary", "secondary"
    permissions: Permissions
    serviceLevel: str  # "basic", "premium", "wealth_management"
    feeStructure: FeeStructure # "percentage", "flat_fee", "hourly"
    startDate: date
    endDate: date
    notes: str
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None

    class Settings:
        name = "advisorclientrel"  # Collection name in MongoDB

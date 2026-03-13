from beanie import Document
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel

class FeeStructure(BaseModel):
    type: str  # "percentage", "flat_fee", "hourly"
    rate: float
    minimumFee: float

    class Settings:
        name = "feestructure"  # Collection name in MongoDB

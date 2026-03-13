from pydantic import BaseModel
from typing import Optional

class RelatedEntity(BaseModel):
    type: str  # "portfolio", "goal", "expense", "income"
    id: str

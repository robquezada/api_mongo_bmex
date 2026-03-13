from pydantic import BaseModel
from typing import Optional

class Receipt(BaseModel):
    url: Optional[str] = None
    filename: Optional[str] = None

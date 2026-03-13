from typing import Any
from beanie import Document
from datetime import datetime


class SystemSetting(Document):
    key: str  # unique
    value: Any  # string, number, object, array
    description: str
    category: str  # "market_data", "notifications", "security", "features"
    isPublic: bool
    lastModified: datetime
    modifiedBy: str  # admin user ID

    class Settings:
        name = "system_settings"



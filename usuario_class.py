from beanie import Document
from datetime import date, datetime
from typing import Optional

class Usuario(Document):
    email: str
    password: str
    role: str
    firstname: str
    lastname: str
    phone: str
    address: str
    dateofbirth: date
    joindate: date
    profilePicture: str
    language: str
    timezone: str
    status: str
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None

    class Settings:
        name = "usuario"  # Collection name in MongoDB


from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime, timezone
from src.models.database import Base

USER_FIELDS = ("id", "name", "email", "role", "created_at", "updated_at")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    role = Column(String(50), default="customer")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

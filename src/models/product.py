from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from datetime import datetime, timezone
from src.models.database import Base

PRODUCT_FIELDS = ("id", "name", "description", "price", "stock", "category", "created_at", "updated_at")


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    category = Column(String(100))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

from sqlalchemy import Column, Integer, String, DateTime
from app.core.database import Base
from datetime import datetime,UTC

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=True)
    phone_number = Column(String, unique=True, nullable=True)

    country = Column(String, nullable=True)
    region = Column(String, nullable=True)
    city = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.now(UTC))

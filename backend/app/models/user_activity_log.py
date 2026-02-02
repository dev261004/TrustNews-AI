from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from app.core.database import Base
from datetime import datetime,UTC

class UserActivityLog(Base):
    __tablename__ = "user_activity_log"

    activity_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    activity_type = Column(String, nullable=False)  # view, search, click
    reference_id = Column(String, nullable=True)

    timestamp = Column(DateTime, default=datetime.now(UTC))

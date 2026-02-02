from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from app.core.database import Base
from datetime import datetime,UTC

class UserPreferenceProfile(Base):
    __tablename__ = "user_preference_profile"

    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)

    top_categories = Column(String, nullable=True)
    preference_scores = Column(String, nullable=True)

    last_updated = Column(DateTime, default=datetime.now(UTC))

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from app.core.database import Base
from datetime import datetime

class NotificationQueue(Base):
    __tablename__ = "notification_queue"

    notification_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    article_id = Column(Integer, ForeignKey("verified_articles.article_id"), nullable=False)

    channel = Column(String, nullable=False)
    priority = Column(String, nullable=False)

    scheduled_time = Column(DateTime, nullable=True)
    status = Column(String, default="pending")

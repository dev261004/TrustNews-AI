from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from app.core.database import Base
from datetime import datetime,UTC

class UserFactCheckRequest(Base):
    __tablename__ = "user_fact_check_requests"

    request_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    submitted_text = Column(String, nullable=False)
    status = Column(String, nullable=False)  # VERIFIED / FAKE / UNDER_REVIEW

    linked_article_id = Column(Integer, ForeignKey("verified_articles.article_id"), nullable=True)

    requested_at = Column(DateTime, default=datetime.now(UTC))
    resolved_at = Column(DateTime, nullable=True)

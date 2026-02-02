from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from app.core.database import Base
from datetime import datetime,UTC

class VerifiedArticle(Base):
    __tablename__ = "verified_articles"

    article_id = Column(Integer, primary_key=True)
    cluster_id = Column(Integer, ForeignKey("news_cluster.cluster_id"))

    verification_status = Column(String, nullable=False)  # VERIFIED / UNDER_REVIEW / FAKE
    final_confidence_score = Column(Float, nullable=False)

    summary = Column(String, nullable=True)
    verified_at = Column(DateTime, default=datetime.now(UTC))

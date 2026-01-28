from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.core.database import Base


class NewsSource(Base):
    __tablename__ = "news_sources"

    source_id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)
    source_type = Column(String, nullable=False)  # rss | api | government
    endpoint_url = Column(String, nullable=False)

    country = Column(String, nullable=True)
    category = Column(String, nullable=True)

    trust_score = Column(Integer, default=70)
    rate_limit_per_min = Column(Integer, default=10)

    # 🔥 NEW
    priority_lane = Column(
        String,
        default="normal",  # emergency | high | normal | low
        index=True,
    )

    active = Column(Boolean, default=True)
    last_fetched_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

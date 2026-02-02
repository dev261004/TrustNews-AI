from sqlalchemy import Column, Integer, String, Text, DateTime,UniqueConstraint,Index
from app.core.database import Base
from datetime import datetime,UTC

class RawNews(Base):
    __tablename__ = "raw_news"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, nullable=False)
    raw_text = Column(Text, nullable=False)
    raw_category = Column(String, nullable=True)
    published_at = Column(DateTime, nullable=True)
    ingested_at = Column(DateTime, default=datetime.now(UTC))
    cap_identifier = Column(String, nullable=True)
    content_hash = Column(String, nullable=False)
    severity = Column(String, nullable=True)
    urgency = Column(String, nullable=True)
    certainty = Column(String, nullable=True)
    
    __table_args__ = (
        UniqueConstraint(
            "source",
            "cap_identifier",
            name="uq_raw_news_source_cap_identifier",
        ),
        Index(
            "ix_raw_news_source_content_hash",
            "source",
            "content_hash",
        ),
    )

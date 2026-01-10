from sqlalchemy import Column, Integer, String, ForeignKey
from app.core.database import Base

class NewsClaim(Base):
    __tablename__ = "news_claims"

    claim_id = Column(Integer, primary_key=True)
    article_id = Column(Integer, ForeignKey("verified_articles.article_id"), nullable=False)

    claim_text = Column(String, nullable=False)
    claim_type = Column(String, nullable=False)  # event, number, location, time

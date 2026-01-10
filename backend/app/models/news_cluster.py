from sqlalchemy import Column, Integer, Float
from app.core.database import Base

class NewsCluster(Base):
    __tablename__ = "news_cluster"

    cluster_id = Column(Integer, primary_key=True)
    representative_news_id = Column(Integer, nullable=False)
    similarity_score = Column(Float, nullable=False)

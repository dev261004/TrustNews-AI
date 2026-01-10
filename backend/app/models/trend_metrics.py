from sqlalchemy import Column, Integer, Float, String, ForeignKey
from app.core.database import Base

class TrendMetrics(Base):
    __tablename__ = "trend_metrics"

    cluster_id = Column(Integer, ForeignKey("news_cluster.cluster_id"), primary_key=True)

    velocity = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)
    geo_scope = Column(String, nullable=True)

    priority_level = Column(Integer, nullable=False)

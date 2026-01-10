from sqlalchemy import Column, Integer, Float, ForeignKey
from app.core.database import Base

class ClaimVerification(Base):
    __tablename__ = "claim_verification"

    verification_id = Column(Integer, primary_key=True)
    claim_id = Column(Integer, ForeignKey("news_claims.claim_id"), nullable=False)

    source_reliability_score = Column(Float, nullable=False)
    cross_source_score = Column(Float, nullable=False)
    temporal_consistency_score = Column(Float, nullable=False)
    plausibility_score = Column(Float, nullable=False)

    final_claim_score = Column(Float, nullable=False)

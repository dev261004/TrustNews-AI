from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import SessionLocal
from app.models.verified_article import VerifiedArticle
from app.models.trend_metrics import TrendMetrics
from app.schemas.news import VerifiedNewsOut

router = APIRouter(tags=["Verified News"])


# -----------------------------
# DB Dependency
# -----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------------
# VERIFIED NEWS LIST
# -----------------------------
@router.get("/", response_model=List[VerifiedNewsOut])
def list_verified_news(
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    trending_only: bool = False,
    min_confidence: float = Query(70.0, ge=0, le=100),
    db: Session = Depends(get_db),
):
    """
    List verified news articles.
    """

    query = (
        db.query(VerifiedArticle)
        .filter(
            VerifiedArticle.verification_status == "VERIFIED",
            VerifiedArticle.final_confidence_score >= min_confidence,
        )
        .order_by(VerifiedArticle.verified_at.desc())
    )

    # Trending filter
    if trending_only:
        query = (
            query.join(
                TrendMetrics,
                TrendMetrics.cluster_id == VerifiedArticle.cluster_id,
            )
            .filter(TrendMetrics.priority_level >= 2)
        )

    articles = query.offset(offset).limit(limit).all()
    return articles

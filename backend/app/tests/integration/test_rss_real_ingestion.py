import pytest
from sqlalchemy.orm import Session

from app.ingestion.rss_fetcher import fetch_rss_source
from app.models.news_source import NewsSource
from app.models.raw_news import RawNews
from app.core.database import SessionLocal

@pytest.mark.integration
def test_real_rss_ingestion_bhaskar():
    """
    Integration test using a real Dainik Bhaskar RSS feed.
    """

    db: Session = SessionLocal()

    try:
        source = NewsSource(
            source_id=1001,
            name="Dainik Bhaskar National (Test)",
            source_type="rss",
            endpoint_url="https://www.bhaskar.com/rss-v1--category-1061.xml",
            category="national",
            country="INDIA",
            rate_limit_per_min=5,
            priority_lane="low",
            active=True,
        )

        fetch_rss_source(db, source)

        raw_news_count = (
            db.query(RawNews)
            .filter(RawNews.source == source.name)
            .count()
        )

        assert raw_news_count > 0, "No news ingested from Bhaskar RSS"

    finally:
        db.query(RawNews).filter(
            RawNews.source == source.name
        ).delete()
        db.commit()
        db.close()

import feedparser
from loguru import logger

from app.ingestion.rate_limiter import RateLimiter
from app.models.news_source import NewsSource
from app.agents.ingestion_agent import NewsIngestionAgent

rate_limiter = RateLimiter()


def fetch_rss_source(db, source: NewsSource):
    if not rate_limiter.allow_request(source):
        return

    logger.info(f"[RSS] Fetching {source.name}")

    try:
        feed = feedparser.parse(source.endpoint_url)
        ingestion_agent = NewsIngestionAgent()

        for entry in feed.entries[:10]:
            payload = {
                "source": source.name,
                "text": entry.get("summary", ""),
                "published_at": entry.get("published"),
                "category": source.category,
                "country": source.country,
            }
            ingestion_agent.ingest(db, payload)

        rate_limiter.record_success(source)

    except Exception as e:
        logger.exception(f"[RSS] Failed {source.name}: {e}")
        rate_limiter.record_failure(source)

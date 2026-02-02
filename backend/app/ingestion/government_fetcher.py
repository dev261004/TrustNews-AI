import time
import requests
from loguru import logger

from app.ingestion.rate_limiter import RateLimiter
from app.agents.ingestion_agent import NewsIngestionAgent
from app.metrics.ingestion_metrics import (
    INGESTION_ARTICLES_TOTAL,
    INGESTION_FAILURES_TOTAL,
    INGESTION_RATE_LIMITED_TOTAL,
    INGESTION_LATENCY_SECONDS,
)
from app.ingestion.government_normalizer import normalize_government_alerts

rate_limiter = RateLimiter()
DEFAULT_TIMEOUT = 8  # emergency feeds must be fast


def fetch_government_source(db, source):
    """
    Fetch official government / emergency feeds.
    Expected JSON-based feeds.
    """

    lane = source.priority_lane  # should be 'emergency'
    start_time = time.time()

    if not rate_limiter.allow_request(source):
        INGESTION_RATE_LIMITED_TOTAL.labels(
            source=source.name,
            lane=lane,
        ).inc()
        return

    try:
        logger.warning(f"[GOV] Fetching emergency feed: {source.name}")

        response = requests.get(
            source.endpoint_url,
            timeout=DEFAULT_TIMEOUT,
        )
        response.raise_for_status()

        data = response.json()

        ingestion_agent = NewsIngestionAgent()
        alerts = normalize_government_alerts(data)

        for alert in alerts:
            payload = {
                "source": source.name,
                "text": alert["text"],
                "published_at": alert.get("published_at"),
                "category": source.category or "emergency",
                "country": source.country,
            }

            ingestion_agent.ingest(db, payload)

            INGESTION_ARTICLES_TOTAL.labels(
                source=source.name,
                lane=lane,
            ).inc()

        rate_limiter.record_success(source)

    except Exception as e:
        INGESTION_FAILURES_TOTAL.labels(
            source=source.name,
            lane=lane,
        ).inc()
        logger.exception(f"[GOV] Failed {source.name}: {e}")
        rate_limiter.record_failure(source)

    finally:
        INGESTION_LATENCY_SECONDS.labels(
            source=source.name,
            lane=lane,
        ).observe(time.time() - start_time)

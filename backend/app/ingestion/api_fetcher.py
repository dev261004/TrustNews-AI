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
from app.ingestion.api_normalizer import extract_articles

rate_limiter = RateLimiter()

DEFAULT_TIMEOUT = 10  # seconds


def fetch_api_source(db, source):
    """
    Generic API-based ingestion fetcher.
    Works with NewsAPI, GNews, MediaStack, Govt APIs, etc.
    """

    lane = source.priority_lane
    start_time = time.time()

    if not rate_limiter.allow_request(source):
        INGESTION_RATE_LIMITED_TOTAL.labels(
            source=source.name,
            lane=lane,
        ).inc()
        return

    try:
        headers = {}
        params = source.default_params or {}

        # 🔐 API key handling (generic)
        if source.api_key:
            params["apiKey"] = source.api_key

        logger.info(f"[API] Fetching {source.name}")

        response = requests.get(
            source.endpoint_url,
            headers=headers,
            params=params,
            timeout=DEFAULT_TIMEOUT,
        )
        response.raise_for_status()

        data = response.json()

        ingestion_agent = NewsIngestionAgent()

        articles = extract_articles(data)

        for article in articles:
            payload = {
                "source": source.name,
                "text": article["text"],
                "published_at": article.get("published_at"),
                "category": source.category,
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
        logger.exception(f"[API] Failed {source.name}: {e}")
        rate_limiter.record_failure(source)

    finally:
        INGESTION_LATENCY_SECONDS.labels(
            source=source.name,
            lane=lane,
        ).observe(time.time() - start_time)

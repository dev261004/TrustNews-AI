import feedparser
import time
from loguru import logger
from bs4 import BeautifulSoup

from app.ingestion.rate_limiter import RateLimiter
from app.models.news_source import NewsSource
from app.ingestion.cap_normalizer import normalize_cap_alerts
from app.ingestion.cap_dedup import is_duplicate_cap_alert
from app.agents.ingestion_agent import NewsIngestionAgent
from app.metrics.ingestion_metrics import (
    INGESTION_ARTICLES_TOTAL,
    INGESTION_FAILURES_TOTAL,
    INGESTION_RATE_LIMITED_TOTAL,
    INGESTION_LATENCY_SECONDS,
)

rate_limiter = RateLimiter()


def clean_html(text: str) -> str:
    return BeautifulSoup(text, "html.parser").get_text(" ", strip=True)


def fetch_rss_source(db, source: NewsSource):
    lane = source.priority_lane
    start_time = time.time()

    if not rate_limiter.allow_request(source):
        INGESTION_RATE_LIMITED_TOTAL.labels(
            source=source.name,
            lane=lane,
        ).inc()
        return

    try:
        feed = feedparser.parse(source.endpoint_url)
        ingestion_agent = NewsIngestionAgent()

        # 🚨 Emergency / CAP alerts
        if lane == "emergency":
            alerts = normalize_cap_alerts(feed.entries)

            for alert in alerts:
                if not alert["text"].strip():
                    logger.warning(
                     f"[CAP] Empty alert skipped | source={source.name} | cap_id={alert['cap_identifier']}"
                 )
                    continue

                if is_duplicate_cap_alert(
                    db, source.name, alert["cap_identifier"],alert["content_hash"]
                ):
                    continue

                payload = {
                    "source": source.name,
                    "text": alert["text"],
                    "published_at": alert["published_at"],
                    "category": "emergency",
                    "country": source.country,
                    "cap_identifier": alert["cap_identifier"],
                    "content_hash": alert["content_hash"],
                    "severity": alert["severity"],
                    "urgency": alert["urgency"],
                    "certainty": alert["certainty"],
                }

                ingestion_agent.ingest(db, payload)

                INGESTION_ARTICLES_TOTAL.labels(
                    source=source.name,
                    lane=lane,
                ).inc()

        # 📰 Normal RSS feeds
        else:
            for entry in feed.entries[:10]:
                text = (
                    (entry.get("content") and entry.get("content")[0].get("value"))
                    or entry.get("description")
                    or entry.get("summary")
                    or entry.get("title")
                    or ""
                )

                text = clean_html(text)

                if not text.strip():
                    logger.warning(
                        f"[RSS] Empty article skipped | source={source.name}"
                    )
                    continue

                payload = {
                    "source": source.name,
                    "text": text,
                    "published_at": entry.get("published"),
                    "category": source.category,
                    "country": source.country,
                }

                ingestion_agent.ingest(db, payload)

                INGESTION_ARTICLES_TOTAL.labels(
                    source=source.name,
                    lane=lane,
                ).inc()

    except Exception:
        INGESTION_FAILURES_TOTAL.labels(
            source=source.name,
            lane=lane,
        ).inc()
        logger.exception(f"[RSS] Failed for source={source.name}")
        rate_limiter.record_failure(source)

    finally:
        INGESTION_LATENCY_SECONDS.labels(
            source=source.name,
            lane=lane,
        ).observe(time.time() - start_time)

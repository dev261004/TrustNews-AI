import time
from sqlalchemy.orm import Session
from loguru import logger

from app.models.raw_news import RawNews
from app.utils.agent_logger import AgentLogger


class NewsIngestionAgent:
    """
    Ingests raw news from trusted sources.
    No verification, no reasoning.
    """

    def ingest(self, db: Session, payload: dict) -> int:
        start = time.time()
        logger.info("[INGESTION] Ingesting raw news")

        raw_news = RawNews(
            source=payload["source"],
            raw_text=payload["text"],
            raw_category=payload.get("category"),
            published_at=payload.get("published_at"),
        )

        db.add(raw_news)
        db.commit()
        db.refresh(raw_news)

        AgentLogger.log_agent_execution(
            db=db,
            agent_name="NewsIngestionAgent",
            input_ref=payload["source"],
            output_ref=str(raw_news.id),
            decision="Raw news stored",
            start_time=start,
        )

        return raw_news.id

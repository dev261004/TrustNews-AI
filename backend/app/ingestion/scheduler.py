from sqlalchemy.orm import Session
from datetime import datetime,UTC
from loguru import logger
from app.models.news_source import NewsSource
from app.ingestion.source_router import route_source_fetch

class IngestionScheduler:
    """
    Ingestion scheduler with priority lanes.
    """

    def run(self, db: Session, lane: str):
        logger.info(f"[SCHEDULER] Running lane={lane}")

        sources = (
            db.query(NewsSource)
            .filter_by(active=True, priority_lane=lane)
            .all()
        )

        for source in sources:
            try:
                route_source_fetch(db, source)
                source.last_fetched_at = datetime.now(UTC)
                db.commit()
            except Exception as e:
                logger.error(
                    f"[SCHEDULER] {source.name} failed: {e}"
                )

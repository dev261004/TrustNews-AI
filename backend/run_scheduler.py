import sys
from loguru import logger

from app.ingestion.scheduler import IngestionScheduler
from app.core.database import SessionLocal


def main():
    if len(sys.argv) < 2:
        raise RuntimeError(
            "Lane required: emergency | high | normal | low"
        )

    lane = sys.argv[1]
    logger.info(f"[RUNNER] Starting scheduler for lane={lane}")

    db = SessionLocal()
    try:
        IngestionScheduler().run(db, lane)
    finally:
        db.close()


if __name__ == "__main__":
    main()

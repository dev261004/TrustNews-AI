from app.agents.supervisor import SupervisorAgent
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.agents.ingestion_agent import NewsIngestionAgent

router = APIRouter(tags=["News"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/ingest")
def ingest_news(payload: dict, db: Session = Depends(get_db)):
    """
    Entry point for new news ingestion.
    """
    supervisor = SupervisorAgent(db)
    return supervisor.handle_new_news_event(payload)
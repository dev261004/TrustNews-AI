from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.agents.ingestion_agent import NewsIngestionAgent

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/ingest")
def ingest_news(payload: dict, db: Session = Depends(get_db)):
    agent = NewsIngestionAgent()
    news_id = agent.ingest(db, payload)
    return {"status": "ingested", "raw_news_id": news_id}

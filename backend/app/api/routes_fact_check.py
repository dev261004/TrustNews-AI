from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.database import SessionLocal
from app.agents.supervisor import SupervisorAgent
from app.models.user_fact_check_request import UserFactCheckRequest

router = APIRouter(tags=["Fact Check"])


# -----------------------------
# DB Dependency
# -----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------------
# FACT CHECK API
# -----------------------------
@router.post("/")
def fact_check_news(
    payload: dict,
    db: Session = Depends(get_db),
):
    """
    User submits news text for fact checking.
    """
    text = payload.get("text")
    user_id = payload.get("user_id")

    if not text:
        return {"error": "Text is required"}

    # 1️⃣ Create fact-check request
    request = UserFactCheckRequest(
        user_id=user_id,
        submitted_text=text,
        status="PENDING",
        requested_at=datetime.utcnow(),
    )
    db.add(request)
    db.commit()
    db.refresh(request)

    # 2️⃣ Trigger verification via Supervisor
    supervisor = SupervisorAgent(db)
    status, score = supervisor.handle_user_fact_check(
        request_id=request.request_id,
        text=text,
    )

    # 3️⃣ Update request status
    request.status = status
    request.resolved_at = datetime.utcnow()
    db.commit()

    return {
        "request_id": request.request_id,
        "status": status,
        "confidence_score": score,
        "message": (
            "Fact check completed"
            if status != "UNDER_REVIEW"
            else "Fact check under review. You will be notified."
        ),
    }

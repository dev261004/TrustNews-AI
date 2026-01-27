from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class VerifiedNewsOut(BaseModel):
    article_id: int
    cluster_id: int
    summary: Optional[str]
    confidence_score: float
    verified_at: datetime

    class Config:
        from_attributes = True

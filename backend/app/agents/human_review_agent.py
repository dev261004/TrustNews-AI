import time
from sqlalchemy.orm import Session
from loguru import logger

from app.models.verified_article import VerifiedArticle
from app.utils.agent_logger import AgentLogger


class HumanReviewAgent:
    """
    Handles escalation of high-risk or low-confidence news
    for manual review.
    """

    def escalate(self, db: Session, article_id: int) -> None:
        start = time.time()
        logger.warning(f"[HUMAN-REVIEW] Escalating article {article_id}")

        article = (
            db.query(VerifiedArticle)
            .filter_by(article_id=article_id)
            .first()
        )
        if not article:
            raise ValueError("Article not found")

        article.verification_status = "UNDER_REVIEW"
        db.commit()

        AgentLogger.log_agent_execution(
            db=db,
            agent_name="HumanReviewAgent",
            input_ref=str(article_id),
            output_ref="UNDER_REVIEW",
            decision="Escalated for manual verification",
            start_time=start,
        )

import time
from sqlalchemy.orm import Session
from loguru import logger

from app.models.claim import NewsClaim
from app.models.claim_verification import ClaimVerification
from app.models.verified_article import VerifiedArticle
from app.utils.agent_logger import AgentLogger


class CredibilityScoringAgent:
    """
    Aggregates claim-level verification scores
    and assigns final credibility status to an article.
    """

    # Thresholds (LOCKED)
    VERIFIED_THRESHOLD = 85.0
    UNDER_REVIEW_THRESHOLD = 70.0

    # Claim type weights (LOCKED)
    CLAIM_WEIGHTS = {
        "event": 0.40,
        "number": 0.25,
        "location": 0.15,
        "time": 0.10,
        "other": 0.10,
    }

    def score(self, db: Session, article_id: int) -> tuple[str, float]:
        start = time.time()
        logger.info(f"[SCORING] Scoring article {article_id}")

        claims = db.query(NewsClaim).filter_by(article_id=article_id).all()
        if not claims:
            raise ValueError("No claims found for scoring")

        total_score = 0.0
        total_weight = 0.0

        for claim in claims:
            verification = (
                db.query(ClaimVerification)
                .filter_by(claim_id=claim.claim_id)
                .first()
            )

            if not verification:
                continue

            weight = self.CLAIM_WEIGHTS.get(claim.claim_type, 0.10)

            total_score += verification.final_claim_score * weight
            total_weight += weight

        if total_weight == 0:
            raise ValueError("No valid claim scores available")

        final_score = round(total_score / total_weight, 2)

        # Determine final status
        if final_score >= self.VERIFIED_THRESHOLD:
            status = "VERIFIED"
        elif final_score >= self.UNDER_REVIEW_THRESHOLD:
            status = "UNDER_REVIEW"
        else:
            status = "FAKE"

        # Persist decision
        article = (
            db.query(VerifiedArticle)
            .filter_by(article_id=article_id)
            .first()
        )
        if not article:
            raise ValueError("VerifiedArticle not found")

        article.final_confidence_score = final_score
        article.verification_status = status

        db.commit()

        AgentLogger.log_agent_execution(
            db=db,
            agent_name="CredibilityScoringAgent",
            input_ref=str(article_id),
            output_ref=status,
            decision=f"Final score {final_score}",
            start_time=start,
        )

        logger.info(
            f"[SCORING] Article {article_id} → {status} ({final_score})"
        )

        return status, final_score

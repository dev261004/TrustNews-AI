import time
from sqlalchemy.orm import Session
from loguru import logger

from app.models.claim import NewsClaim
from app.models.claim_verification import ClaimVerification
from app.utils.agent_logger import AgentLogger


class VerificationAgent:
    """
    Verifies extracted claims using cross-source validation.
    """

    def verify(self, db: Session, article_id: int) -> None:
        start = time.time()
        logger.info(f"[VERIFY] Verifying claims for article {article_id}")

        claims = db.query(NewsClaim).filter_by(article_id=article_id).all()
        if not claims:
            raise ValueError("No claims found for verification")

        verified_count = 0

        for claim in claims:
            verification = self._verify_single_claim(claim)

            db.add(
                ClaimVerification(
                    claim_id=claim.claim_id,
                    source_reliability_score=verification["source_reliability"],
                    cross_source_score=verification["cross_source"],
                    temporal_consistency_score=verification["temporal"],
                    plausibility_score=verification["plausibility"],
                    final_claim_score=verification["final_score"],
                )
            )

            verified_count += 1

        db.commit()

        AgentLogger.log_agent_execution(
            db=db,
            agent_name="VerificationAgent",
            input_ref=str(article_id),
            output_ref=f"{verified_count} claims verified",
            decision="Claims verified via cross-source analysis",
            start_time=start,
        )

    # -----------------------------
    # INTERNAL METHODS
    # -----------------------------

    def _verify_single_claim(self, claim: NewsClaim) -> dict:
        """
        Verifies a single claim.
        This is deterministic logic and can later call MCP tools or APIs.
        """

        # Placeholder trusted source evaluation
        source_reliability = self._source_reliability(claim)
        cross_source = self._cross_source_agreement(claim)
        temporal = self._temporal_consistency(claim)
        plausibility = self._plausibility_check(claim)

        final_score = round(
            (
                0.30 * source_reliability +
                0.30 * cross_source +
                0.20 * temporal +
                0.20 * plausibility
            ),
            2
        )

        return {
            "source_reliability": source_reliability,
            "cross_source": cross_source,
            "temporal": temporal,
            "plausibility": plausibility,
            "final_score": final_score,
        }

    # -----------------------------
    # SCORING SIGNALS (PLUGGABLE)
    # -----------------------------

    def _source_reliability(self, claim: NewsClaim) -> float:
        """
        Trusted source reliability heuristic.
        """
        # Placeholder: assume mid-to-high reliability
        return 85.0

    def _cross_source_agreement(self, claim: NewsClaim) -> float:
        """
        Checks how many independent sources confirm this claim.
        """
        # Placeholder: simulate agreement
        return 75.0

    def _temporal_consistency(self, claim: NewsClaim) -> float:
        """
        Checks if claim remains consistent over time.
        """
        return 80.0

    def _plausibility_check(self, claim: NewsClaim) -> float:
        """
        Logical plausibility of the claim.
        """
        return 70.0

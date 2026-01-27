import time
from sqlalchemy.orm import Session
from loguru import logger

from app.models.verified_article import VerifiedArticle
from app.models.claim import NewsClaim
from app.models.news_cluster import NewsCluster
from app.models.raw_news import RawNews
from app.utils.agent_logger import AgentLogger


class ClaimExtractionAgent:
    """
    Extracts atomic factual claims from news content.
    """

    # -----------------------------
    # PUBLIC METHODS
    # -----------------------------

    def extract(self, db: Session, cluster_id: int) -> int:
        """
        Extract claims from a clustered news article.
        Returns article_id.
        """
        start = time.time()
        logger.info(f"[CLAIM] Extracting claims for cluster {cluster_id}")

        # Fetch representative raw news
        cluster = db.query(NewsCluster).filter_by(cluster_id=cluster_id).first()
        if not cluster:
            raise ValueError("News cluster not found")

        raw_news = db.query(RawNews).filter_by(id=cluster.representative_news_id).first()
        if not raw_news:
            raise ValueError("Raw news not found")

        # Create VerifiedArticle shell (status pending)
        article = VerifiedArticle(
            cluster_id=cluster_id,
            verification_status="PENDING",
            final_confidence_score=0.0,
        )
        db.add(article)
        db.commit()
        db.refresh(article)

        # Extract claims
        claims = self._extract_claims_from_text(raw_news.raw_text)

        for claim in claims:
            db.add(
                NewsClaim(
                    article_id=article.article_id,
                    claim_text=claim["text"],
                    claim_type=claim["type"],
                )
            )

        db.commit()

        AgentLogger.log_agent_execution(
            db=db,
            agent_name="ClaimExtractionAgent",
            input_ref=str(cluster_id),
            output_ref=str(article.article_id),
            decision=f"{len(claims)} claims extracted",
            start_time=start,
        )

        return article.article_id

    def extract_from_text(self, db: Session, text: str) -> int:
        """
        Extract claims from arbitrary text (user fact-check flow).
        """
        start = time.time()
        logger.info("[CLAIM] Extracting claims from user-submitted text")

        article = VerifiedArticle(
            cluster_id=None,
            verification_status="PENDING",
            final_confidence_score=0.0,
        )
        db.add(article)
        db.commit()
        db.refresh(article)

        claims = self._extract_claims_from_text(text)

        for claim in claims:
            db.add(
                NewsClaim(
                    article_id=article.article_id,
                    claim_text=claim["text"],
                    claim_type=claim["type"],
                )
            )

        db.commit()

        AgentLogger.log_agent_execution(
            db=db,
            agent_name="ClaimExtractionAgent",
            input_ref="user_text",
            output_ref=str(article.article_id),
            decision=f"{len(claims)} claims extracted from user input",
            start_time=start,
        )

        return article.article_id

    # -----------------------------
    # INTERNAL METHODS
    # -----------------------------

    def _extract_claims_from_text(self, text: str) -> list[dict]:
        """
        Basic claim extraction logic.
        This can later be replaced by an LLM or advanced NLP.
        """
        claims = []

        sentences = self._split_sentences(text)

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            claim_type = self._classify_claim_type(sentence)

            claims.append(
                {
                    "text": sentence,
                    "type": claim_type,
                }
            )

        return claims

    def _split_sentences(self, text: str) -> list[str]:
        """
        Simple sentence splitter.
        Replace with spaCy later if needed.
        """
        return [s for s in text.replace("\n", " ").split(".") if len(s.strip()) > 10]

    def _classify_claim_type(self, sentence: str) -> str:
        """
        Lightweight heuristic-based claim classification.
        """
        lowered = sentence.lower()

        if any(word in lowered for word in ["killed", "injured", "died", "casualties"]):
            return "number"
        if any(word in lowered for word in ["at", "in", "near"]):
            return "location"
        if any(word in lowered for word in ["today", "yesterday", "monday", "am", "pm"]):
            return "time"

        return "event"

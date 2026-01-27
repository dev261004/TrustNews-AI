import time
from sqlalchemy.orm import Session
from loguru import logger

from app.agents.ingestion_agent import NewsIngestionAgent
from app.agents.dedup_agent import DeduplicationAgent
from app.agents.claim_extraction_agent import ClaimExtractionAgent
from app.agents.verification_agent import VerificationAgent
from app.agents.scoring_agent import CredibilityScoringAgent
from app.agents.human_review_agent import HumanReviewAgent

from app.models.verified_article import VerifiedArticle
from app.utils.agent_logger import AgentLogger
from app.agents.trend_detection_agent import TrendDetectionAgent
from app.agents.notification_decision_agent import NotificationDecisionAgent


class SupervisorAgent:
    """
    Central orchestrator for the Agentic News Intelligence System.
    """

    def __init__(self, db: Session):
        self.db = db

        # Initialize agents
        self.ingestion_agent = NewsIngestionAgent()
        self.dedup_agent = DeduplicationAgent()
        self.claim_agent = ClaimExtractionAgent()
        self.verification_agent = VerificationAgent()
        self.scoring_agent = CredibilityScoringAgent()
        self.human_review_agent = HumanReviewAgent()
        self.trend_agent = TrendDetectionAgent()
        self.notification_agent = NotificationDecisionAgent()
    # -----------------------------
    # EVENT: NEW NEWS ARRIVAL
    # -----------------------------
    def handle_new_news_event(self, news_payload: dict):
        start = time.time()
        logger.info("[SUPERVISOR] New news event received")

        # 1️⃣ Ingest raw news
        raw_news_id = self.ingestion_agent.ingest(self.db, news_payload)

        # 2️⃣ Deduplicate & cluster
        cluster_id = self.dedup_agent.cluster(self.db, raw_news_id)

        # 3️⃣ Extract claims
        article_id = self.claim_agent.extract(self.db, cluster_id)

        # 4️⃣ Verify claims
        self.verification_agent.verify(self.db, article_id)

        # 5️⃣ Score credibility
        status, score = self.scoring_agent.score(self.db, article_id)

        # 6️⃣ Branch decision
        if status == "VERIFIED":
            logger.info(f"[SUPERVISOR] Article {article_id} verified")

    # 🔹 Fetch article to get cluster_id
            article = (
             self.db.query(VerifiedArticle)
             .filter_by(article_id=article_id)
             .first()
            )

    # 🔹 6A: Trigger trend detection (Supervisor does NOT interpret result)
            trend_level = self.trend_agent.process_verified_article(
        db=self.db,
        cluster_id=article.cluster_id,
        geo_scope=news_payload.get("country", "IN"),
           )

    # 🔹 6B: Pass signal forward to notification decision agent
            self.notification_agent.decide(
        db=self.db,
        article_id=article_id,
        trend_level=trend_level,
          )


        elif status == "UNDER_REVIEW":
            logger.warning(f"[SUPERVISOR] Article {article_id} under review")
            self.human_review_agent.escalate(self.db, article_id)

        elif status == "FAKE":
            logger.error(f"[SUPERVISOR] Article {article_id} marked fake")

        # 7️⃣ Log orchestration decision
        AgentLogger.log_agent_execution(
            db=self.db,
            agent_name="SupervisorAgent",
            input_ref=str(raw_news_id),
            output_ref=str(article_id),
            decision=f"Final status: {status}",
            start_time=start,
        )

        return {
            "raw_news_id": raw_news_id,
            "article_id": article_id,
            "status": status,
            "score": score,
        }

    # -----------------------------
    # EVENT: USER FACT CHECK REQUEST
    # -----------------------------
    def handle_user_fact_check(self, request_id: int, text: str):
        start = time.time()
        logger.info(f"[SUPERVISOR] User fact-check request {request_id}")

        # Reuse verification pipeline
        article_id = self.claim_agent.extract_from_text(self.db, text)
        self.verification_agent.verify(self.db, article_id)
        status, score = self.scoring_agent.score(self.db, article_id)

        if status == "UNDER_REVIEW":
            self.human_review_agent.escalate(self.db, article_id)

        AgentLogger.log_agent_execution(
            db=self.db,
            agent_name="SupervisorAgent",
            input_ref=f"fact_check:{request_id}",
            output_ref=str(article_id),
            decision=f"Fact-check result: {status}",
            start_time=start,
        )

        return status, score

import time
from loguru import logger
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.user_subscription import UserSubscription
from app.models.notification_queue import NotificationQueue
from app.models.verified_article import VerifiedArticle
from app.models.trend_metrics import TrendMetrics
from app.utils.agent_logger import AgentLogger
from app.core.redis import RedisClient


class NotificationDecisionAgent:
    """
    Decides notification eligibility, channel, and timing.
    """

    def __init__(self):
        self.redis = RedisClient.get_client()

    def decide(
        self,
        db: Session,
        article_id: int,
        trend_level: str,
    ) -> int:
        """
        Returns number of notifications queued.
        """
        start = time.time()
        logger.info(f"[NOTIFY] Evaluating notifications for article {article_id}")

        article = (
            db.query(VerifiedArticle)
            .filter_by(article_id=article_id, verification_status="VERIFIED")
            .first()
        )
        if not article:
            logger.warning("[NOTIFY] Article not eligible for notification")
            return 0

        users = db.query(User).all()
        queued = 0

        for user in users:
            subscriptions = (
                db.query(UserSubscription)
                .filter_by(user_id=user.id, active=True)
                .all()
            )

            for sub in subscriptions:
                if not self._eligible(user, sub, article, trend_level):
                    continue

                schedule_time, priority = self._timing_and_priority(
                    sub.frequency, trend_level
                )

                db.add(
                    NotificationQueue(
                        user_id=user.id,
                        article_id=article.article_id,
                        channel=sub.channel,
                        priority=priority,
                        scheduled_time=schedule_time,
                    )
                )
                queued += 1

        db.commit()

        AgentLogger.log_agent_execution(
            db=db,
            agent_name="NotificationDecisionAgent",
            input_ref=str(article_id),
            output_ref=str(queued),
            decision=f"{queued} notifications queued",
            start_time=start,
        )

        logger.info(f"[NOTIFY] Queued {queued} notifications")
        return queued

    # -----------------------------
    # INTERNAL LOGIC
    # -----------------------------

    def _eligible(
        self,
        user: User,
        sub: UserSubscription,
        article: VerifiedArticle,
        trend_level: str,
    ) -> bool:
        """
        Eligibility rules.
        """

        # Emergency override
        emergency_key = f"emergency:cluster:{article.cluster_id}"
        if sub.emergency_enabled and self.redis.exists(emergency_key):
            return True

        # Category filtering (if specified)
        if sub.category:
            # Category logic can be improved later
            return True

        # Default fallback
        return True

    def _timing_and_priority(self, frequency: str, trend_level: str):
        """
        Determines delivery timing and priority.
        """
        if trend_level in ["BREAKING", "EMERGENCY"]:
            return None, "HIGH"

        if frequency == "instant":
            return None, "MEDIUM"

        # digest case
        return None, "LOW"

import time
from loguru import logger
from sqlalchemy.orm import Session

from app.core.redis import RedisClient
from app.models.trend_metrics import TrendMetrics
from app.utils.agent_logger import AgentLogger


class TrendDetectionAgent:
    """
    Detects trending and breaking news using Redis velocity tracking.
    """

    # Thresholds (LOCKED)
    TRENDING_THRESHOLD = 10       # mentions/hour
    BREAKING_THRESHOLD = 25       # mentions/hour
    EMERGENCY_THRESHOLD = 40      # mentions/hour

    WINDOW_SECONDS = 3600  # 1 hour window

    def __init__(self):
        self.redis = RedisClient.get_client()

    def process_verified_article(
        self,
        db: Session,
        cluster_id: int,
        geo_scope: str | None = None,
    ) -> str:
        """
        Called whenever an article is VERIFIED.
        Returns trend level: NORMAL | TRENDING | BREAKING | EMERGENCY
        """
        start = time.time()
        logger.info(f"[TREND] Processing cluster {cluster_id}")

        key = f"trend:cluster:{cluster_id}"

        # 1️⃣ Increment velocity counter
        current_count = self.redis.incr(key)

        # Ensure TTL
        self.redis.expire(key, self.WINDOW_SECONDS)

        # 2️⃣ Determine trend level
        if current_count >= self.EMERGENCY_THRESHOLD:
            level = "EMERGENCY"
            self._flag_emergency(cluster_id)

        elif current_count >= self.BREAKING_THRESHOLD:
            level = "BREAKING"

        elif current_count >= self.TRENDING_THRESHOLD:
            level = "TRENDING"

        else:
            level = "NORMAL"

        # 3️⃣ Update Redis global trending (ZSET)
        self.redis.zincrby("trend:global", 1, str(cluster_id))

        # 4️⃣ Persist snapshot (SQL for audit)
        self._persist_trend_snapshot(
            db=db,
            cluster_id=cluster_id,
            velocity=current_count,
            geo_scope=geo_scope,
            level=level,
        )

        # 5️⃣ Log execution
        AgentLogger.log_agent_execution(
            db=db,
            agent_name="TrendDetectionAgent",
            input_ref=str(cluster_id),
            output_ref=level,
            decision=f"Velocity={current_count}",
            start_time=start,
        )

        logger.info(
            f"[TREND] Cluster {cluster_id} → {level} ({current_count}/hr)"
        )

        return level

    # -----------------------------
    # INTERNAL METHODS
    # -----------------------------

    def _flag_emergency(self, cluster_id: int):
        """
        Set emergency flag for immediate alerts.
        """
        key = f"emergency:cluster:{cluster_id}"
        self.redis.set(key, "true", ex=600)
        logger.warning(f"[EMERGENCY] Cluster {cluster_id} flagged")

    def _persist_trend_snapshot(
        self,
        db: Session,
        cluster_id: int,
        velocity: int,
        geo_scope: str | None,
        level: str,
    ):
        """
        Store trend snapshot in SQL (auditable state).
        """
        trend = (
            db.query(TrendMetrics)
            .filter_by(cluster_id=cluster_id)
            .first()
        )

        if not trend:
            trend = TrendMetrics(
                cluster_id=cluster_id,
                velocity=velocity,
                volume=1,
                geo_scope=geo_scope,
                priority_level=self._priority_from_level(level),
            )
            db.add(trend)
        else:
            trend.velocity = velocity
            trend.volume += 1
            trend.priority_level = self._priority_from_level(level)

        db.commit()

    def _priority_from_level(self, level: str) -> int:
        return {
            "NORMAL": 1,
            "TRENDING": 2,
            "BREAKING": 3,
            "EMERGENCY": 4,
        }.get(level, 1)

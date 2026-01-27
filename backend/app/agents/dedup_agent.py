import time
from sqlalchemy.orm import Session
from loguru import logger

from app.models.raw_news import RawNews
from app.models.news_cluster import NewsCluster
from app.utils.agent_logger import AgentLogger


class DeduplicationAgent:
    """
    Detects duplicate or semantically similar news
    and assigns a cluster ID.
    """

    SIMILARITY_THRESHOLD = 0.80  # can be tuned later

    def cluster(self, db: Session, raw_news_id: int) -> int:
        start = time.time()
        logger.info(f"[DEDUP] Clustering raw news {raw_news_id}")

        raw_news = db.query(RawNews).filter_by(id=raw_news_id).first()
        if not raw_news:
            raise ValueError("Raw news not found")

        # 1️⃣ Try to find an existing cluster
        existing_cluster = self._find_similar_cluster(db, raw_news.raw_text)

        if existing_cluster:
            decision = f"Matched existing cluster {existing_cluster.cluster_id}"
            cluster_id = existing_cluster.cluster_id
        else:
            # 2️⃣ Create a new cluster
            new_cluster = NewsCluster(
                representative_news_id=raw_news.id,
                similarity_score=1.0,
            )
            db.add(new_cluster)
            db.commit()
            db.refresh(new_cluster)

            decision = f"Created new cluster {new_cluster.cluster_id}"
            cluster_id = new_cluster.cluster_id

        AgentLogger.log_agent_execution(
            db=db,
            agent_name="DeduplicationAgent",
            input_ref=str(raw_news_id),
            output_ref=str(cluster_id),
            decision=decision,
            start_time=start,
        )

        return cluster_id

    # -----------------------------
    # INTERNAL METHODS
    # -----------------------------

    def _find_similar_cluster(self, db: Session, text: str) -> NewsCluster | None:
        """
        Placeholder similarity logic.
        Can be replaced with vector DB similarity later.
        """
        clusters = db.query(NewsCluster).all()

        for cluster in clusters:
            # Fetch representative text
            rep_news = db.query(RawNews).filter_by(
                id=cluster.representative_news_id
            ).first()

            if not rep_news:
                continue

            similarity = self._text_similarity(text, rep_news.raw_text)

            if similarity >= self.SIMILARITY_THRESHOLD:
                cluster.similarity_score = similarity
                db.commit()
                return cluster

        return None

    def _text_similarity(self, text1: str, text2: str) -> float:
        """
        Simple heuristic similarity (baseline).
        Replace with embeddings later.
        """
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())

        if not words1 or not words2:
            return 0.0

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        return len(intersection) / len(union)

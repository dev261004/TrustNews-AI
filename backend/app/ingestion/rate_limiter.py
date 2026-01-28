from loguru import logger
from app.core.redis import RedisClient
from app.models.news_source import NewsSource


class RateLimiter:
    """
    Redis-based rate limiting and backoff for ingestion sources.
    """

    def __init__(self):
        self.redis = RedisClient.get_client()

    def allow_request(self, source: NewsSource) -> bool:
        """
        Returns True if request is allowed, False otherwise.
        """
        rate_key = f"rate:{source.source_id}"
        backoff_key = f"backoff:{source.source_id}"

        # 1️⃣ Check backoff
        if self.redis.exists(backoff_key):
            logger.warning(
                f"[RATE] Source {source.name} in backoff"
            )
            return False

        # 2️⃣ Increment rate counter
        count = self.redis.incr(rate_key)

        if count == 1:
            self.redis.expire(rate_key, 60)

        if count > source.rate_limit_per_min:
            logger.warning(
                f"[RATE] Rate limit exceeded for {source.name}"
            )
            return False

        return True

    def record_failure(self, source: NewsSource):
        """
        Apply exponential backoff on failures.
        """
        fail_key = f"fail:{source.source_id}"
        backoff_key = f"backoff:{source.source_id}"

        fails = self.redis.incr(fail_key)
        self.redis.expire(fail_key, 3600)

        backoff_seconds = min(2 ** fails, 300)  # max 5 min

        self.redis.set(backoff_key, "1", ex=backoff_seconds)

        logger.error(
            f"[RATE] Backoff applied to {source.name} for {backoff_seconds}s"
        )

    def record_success(self, source: NewsSource):
        """
        Reset failure counters on success.
        """
        self.redis.delete(f"fail:{source.source_id}")
        self.redis.delete(f"backoff:{source.source_id}")

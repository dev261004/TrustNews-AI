import redis
from app.core.config import settings
from loguru import logger

class RedisClient:
    _client: redis.Redis | None = None

    @classmethod
    def get_client(cls) -> redis.Redis:
        """
        Singleton Redis client.
        Reused across agents, services, and background tasks.
        """
        if cls._client is None:
            try:
                cls._client = redis.Redis.from_url(
                    settings.REDIS_URL,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                    retry_on_timeout=True,
                    ssl_cert_reqs=None,
                )

                # Health check
                cls._client.ping()
                logger.info("Redis connection established")

            except Exception as e:
                logger.error(f"Redis connection failed: {e}")
                raise RuntimeError("Redis is not available")

        return cls._client


# Dependency-style helper (optional, for FastAPI routes)
def get_redis() -> redis.Redis:
    return RedisClient.get_client()

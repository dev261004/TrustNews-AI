from unittest.mock import MagicMock
from app.ingestion.rate_limiter import RateLimiter


def test_rate_limiter_allows_first_request(rss_source):
    limiter = RateLimiter()
    limiter.redis = MagicMock()

    limiter.redis.exists.return_value = False
    limiter.redis.incr.return_value = 1

    assert limiter.allow_request(rss_source) is True

def test_backoff_on_failure(rss_source):
    limiter = RateLimiter()
    limiter.redis = MagicMock()

    limiter.redis.incr.return_value = 2

    limiter.record_failure(rss_source)

    limiter.redis.set.assert_called()

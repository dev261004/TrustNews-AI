import pytest
from unittest.mock import MagicMock

from app.models.news_source import NewsSource


@pytest.fixture
def fake_db():
    return MagicMock()


@pytest.fixture
def rss_source():
    return NewsSource(
        source_id=1,
        name="Test RSS",
        source_type="rss",
        endpoint_url="https://example.com/rss",
        category="disaster",
        country="IN",
        rate_limit_per_min=10,
        priority_lane="normal",
        active=True,
    )

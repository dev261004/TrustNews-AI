from unittest.mock import patch, MagicMock

from app.ingestion.rss_fetcher import fetch_rss_source


@patch("app.ingestion.rss_fetcher.feedparser.parse")
@patch("app.ingestion.rss_fetcher.NewsIngestionAgent")
@patch("app.ingestion.rss_fetcher.rate_limiter")
def test_rss_fetch_success(
    mock_rate_limiter,
    mock_ingestion_agent,
    mock_feedparser,
    fake_db,
    rss_source,
):
    # Arrange
    mock_rate_limiter.allow_request.return_value = True

    mock_feedparser.return_value.entries = [
        {
            "summary": "Earthquake hits India",
            "published": "2026-01-10",
        }
    ]

    agent_instance = mock_ingestion_agent.return_value

    # Act
    fetch_rss_source(fake_db, rss_source)

    # Assert
    agent_instance.ingest.assert_called_once()
    mock_rate_limiter.record_success.assert_called_once()

@patch("app.ingestion.rss_fetcher.rate_limiter")
def test_rss_rate_limited(
    mock_rate_limiter,
    fake_db,
    rss_source,
):
    mock_rate_limiter.allow_request.return_value = False

    fetch_rss_source(fake_db, rss_source)

    # No ingestion when rate limited
    mock_rate_limiter.record_success.assert_not_called()

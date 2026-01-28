from unittest.mock import patch

from app.ingestion.scheduler import IngestionScheduler


@patch("app.ingestion.scheduler.route_source_fetch")
def test_scheduler_runs_sources(
    mock_route_fetch,
    fake_db,
    rss_source,
):
    fake_db.query.return_value.filter_by.return_value.all.return_value = [
        rss_source
    ]

    scheduler = IngestionScheduler()
    scheduler.run(fake_db, lane="normal")

    mock_route_fetch.assert_called_once()

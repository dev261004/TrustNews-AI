from app.models.news_source import NewsSource
from app.ingestion.rss_fetcher import fetch_rss_source
from app.ingestion.api_fetcher import fetch_api_source
# from app.ingestion.api_fetcher import fetch_api_source


def route_source_fetch(db, source: NewsSource):
    if source.source_type == "rss":
        fetch_rss_source(db, source)

    elif source.source_type == "api":
        fetch_api_source(db, source)

    elif source.source_type == "government":
        fetch_api_source(db, source)

    else:
        raise ValueError("Unsupported source type")

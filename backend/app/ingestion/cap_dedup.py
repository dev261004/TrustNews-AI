def is_duplicate_cap_alert(
    db,
    source_name: str,
    cap_identifier: str,
    content_hash: str,
) -> bool:
    from app.models.raw_news import RawNews

    query = db.query(RawNews).filter(RawNews.source == source_name)

    if cap_identifier:
        query = query.filter(
            (RawNews.cap_identifier == cap_identifier)
            | (RawNews.content_hash == content_hash)
        )
    else:
        query = query.filter(RawNews.content_hash == content_hash)

    return query.first() is not None

def normalize_government_alerts(data: dict) -> list[dict]:
    """
    Normalize government / emergency feed formats
    into canonical ingestion payloads.
    """

    alerts = []

    # Example: NDMA / FEMA style
    if "alerts" in data:
        for item in data["alerts"]:
            alerts.append({
                "text": item.get("description") or item.get("message", ""),
                "published_at": item.get("sent") or item.get("date"),
            })

    # Example: IMD / Weather feeds
    elif "warnings" in data:
        for item in data["warnings"]:
            alerts.append({
                "text": item.get("warning_text", ""),
                "published_at": item.get("issued_at"),
            })

    return alerts

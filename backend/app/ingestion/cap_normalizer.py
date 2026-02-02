import hashlib


def normalize_cap_alerts(feed_entries: list[dict]) -> list[dict]:
    alerts = []

    for entry in feed_entries:
        cap = entry.get("cap", {})
        info = cap.get("info", {})

        text = " | ".join(
            filter(
                None,
                [
                    info.get("headline"),
                    info.get("event"),
                    info.get("description"),
                    info.get("instruction"),
                    info.get("area", {}).get("areaDesc"),
                ],
            )
        )

        if not text:
            text = entry.get("title") or ""

        text_clean = text.strip()

        content_hash = hashlib.sha256(
            text_clean.lower().encode("utf-8")
        ).hexdigest()

        cap_identifier = (
            cap.get("identifier")
            or entry.get("id")
            or hashlib.sha256(
                f"{entry.get('title')}-{entry.get('published')}".encode()
            ).hexdigest()
        )

        alerts.append(
            {
                "cap_identifier": cap_identifier,
                "content_hash": content_hash,  # 🔥 NEW
                "text": text_clean,
                "published_at": entry.get("published"),
                "severity": info.get("severity", "Unknown"),
                "urgency": info.get("urgency", "Unknown"),
                "certainty": info.get("certainty", "Unknown"),
            }
        )

    return alerts

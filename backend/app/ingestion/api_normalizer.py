def extract_articles(data: dict) -> list[dict]:
    """
    Normalize API responses into canonical article format.

    Returns:
    [
      {
        "text": "...",
        "published_at": "..."
      }
    ]
    """

    articles = []

    # 📰 NewsAPI / GNews style
    if "articles" in data:
        for item in data["articles"]:
            articles.append({
                "text": item.get("content") or item.get("description") or "",
                "published_at": item.get("publishedAt"),
            })

    # 🏛️ Government / custom APIs
    elif "data" in data:
        for item in data["data"]:
            articles.append({
                "text": item.get("summary") or item.get("text") or "",
                "published_at": item.get("date"),
            })

    return articles

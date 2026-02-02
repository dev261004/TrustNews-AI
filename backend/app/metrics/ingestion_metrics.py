from prometheus_client import Counter, Histogram

# -----------------------------
# Counters
# -----------------------------

INGESTION_ARTICLES_TOTAL = Counter(
    "ingestion_articles_total",
    "Total number of articles ingested",
    ["source", "lane"],
)

INGESTION_FAILURES_TOTAL = Counter(
    "ingestion_failures_total",
    "Total ingestion failures",
    ["source", "lane"],
)

INGESTION_RATE_LIMITED_TOTAL = Counter(
    "ingestion_rate_limited_total",
    "Total rate-limited ingestion attempts",
    ["source", "lane"],
)

# -----------------------------
# Latency Histogram
# -----------------------------

INGESTION_LATENCY_SECONDS = Histogram(
    "ingestion_latency_seconds",
    "Ingestion latency in seconds",
    ["source", "lane"],
)

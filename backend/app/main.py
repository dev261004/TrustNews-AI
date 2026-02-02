from fastapi import FastAPI
from app.utils.logger import configure_logging
from app.core.config import settings
from app.api.routes_news import router as news_router
from app.api.routes_fact_check import router as fact_router

app = FastAPI(
    title="TrustNews-AI",
    description="Verified, AI-driven news intelligence",
    version="1.0.0"
)

app.include_router(news_router, prefix="/news")
app.include_router(fact_router, prefix="/fact-check")

from app.api.routes_verified_news import router as verified_news_router

app.include_router(
    verified_news_router,
    prefix="/verified-news",
)

from app.api.routes_users import router as user_router

app.include_router(user_router, prefix="/users")


from app.api.routes_metrics import router as metrics_router

app.include_router(metrics_router)

@app.get("/")
def health_check():
    return {"status": "running", "system": "agentic-news-ai"}

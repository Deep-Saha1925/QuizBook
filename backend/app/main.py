from fastapi import FastAPI

from app.api import demo
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Turn your study material into quizzes.",
    version="0.1.0",
    debug=settings.debug,
)

app.include_router(demo.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Tell callers that the server is alive."""
    return {
        "status": "ok",
        "service": "quizbook-api",
        "environment": settings.environment,
    }
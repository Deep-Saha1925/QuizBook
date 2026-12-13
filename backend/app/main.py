from fastapi import FastAPI

from app.api import demo

app = FastAPI(
    title="QuizBook API",
    description="Turn your study material into quizzes.",
    version="0.1.0",
)

app.include_router(demo.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Tell callers that the server is alive."""
    return {"status": "ok", "service": "quizbook-api"}
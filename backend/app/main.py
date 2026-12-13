from fastapi import FastAPI

# Create the application object. Uvicorn will look for this variable.
app = FastAPI(
    title="QuizBook API",
    description="Turn your study material into quizzes.",
    version="0.1.0",
)

@app.get("/health")
def health_check() -> dict[str, str]:
    """Tell callers that the server is alive."""
    return {"status": "ok", "service": "quizbook-api"}
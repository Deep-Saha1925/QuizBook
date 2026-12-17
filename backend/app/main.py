from fastapi import FastAPI

from app.api import auth, demo, documents, health, library, quizzes, search
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Turn your study material into quizzes.",
    version="0.1.0",
    debug=settings.debug,
)

app.include_router(health.router)
app.include_router(demo.router)
app.include_router(auth.router)
app.include_router(library.router)
app.include_router(documents.router)
app.include_router(search.router)
app.include_router(quizzes.router)
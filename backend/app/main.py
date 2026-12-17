from fastapi import FastAPI

from app.api import auth, demo, documents, health, library, quizzes, search
from app.core.config import get_settings
from fastapi.middleware.cors import CORSMiddleware

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Turn your study material into quizzes.",
    version="0.1.0",
    debug=settings.debug,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(demo.router)
app.include_router(auth.router)
app.include_router(library.router)
app.include_router(documents.router)
app.include_router(search.router)
app.include_router(quizzes.router)
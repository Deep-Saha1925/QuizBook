from fastapi import FastAPI

from app.api import auth, demo, documents, health, library, quizzes, search
from app.core.config import get_settings
from fastapi.middleware.cors import CORSMiddleware

settings = get_settings()

is_prod = settings.environment == "production"

app = FastAPI(
    title=settings.app_name,
    description="Turn your study material into quizzes.",
    version="0.1.0",
    debug=settings.debug,
    docs_url=None if is_prod else "/docs",
    redoc_url=None,
    openapi_url=None if is_prod else "/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(health.router)
app.include_router(demo.router)
app.include_router(auth.router)
app.include_router(library.router)
app.include_router(documents.router)
app.include_router(search.router)
app.include_router(quizzes.router)
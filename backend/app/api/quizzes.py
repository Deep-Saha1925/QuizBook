import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_teacher
from app.database.session import get_db
from app.models import Teacher
from app.schemas.quiz import QuizGenerateRequest
from app.services.generation_service.quiz_generator import generate_quiz

router = APIRouter(prefix="/quizzes", tags=["quizzes"])
logger = logging.getLogger(__name__)


@router.post("/generate")
def generate(
    data: QuizGenerateRequest,
    teacher: Annotated[Teacher, Depends(get_current_teacher)],
    db: Annotated[Session, Depends(get_db)],
) -> dict:
    try:
        return generate_quiz(db, teacher.id, data)
    except RuntimeError as exc:  # e.g. missing API key
        raise HTTPException(503, str(exc))
    except Exception:
        logger.exception("Quiz generation failed")
        raise HTTPException(502, "The language model request failed. Try again.")
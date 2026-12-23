import logging
from typing import Annotated
import re

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.services.export_service.pdf import build_quiz_pdf

from app.api.deps import get_current_teacher
from app.database.session import get_db
from app.models import Question, Quiz, Teacher
from app.schemas.quiz import QuestionUpdate, QuizGenerateRequest, QuizSave
from app.services.generation_service.quiz_generator import generate_quiz, regenerate_question

router = APIRouter(prefix="/quizzes", tags=["quizzes"])
logger = logging.getLogger(__name__)

CurrentTeacher = Annotated[Teacher, Depends(get_current_teacher)]
DB = Annotated[Session, Depends(get_db)]


def _question_dict(q: Question) -> dict:
    return {
        "id": q.id,
        "question": q.question_text,
        "options": q.options,
        "correct_index": q.correct_index,
        "explanation": q.explanation,
        "difficulty": q.difficulty,
        "supporting_text": q.supporting_text,
        "document": q.document_title,
        "page": q.page_number,
        "type": q.question_type,
        "answer_text": q.answer_text,
    }


def _own_quiz(db: Session, teacher_id: int, quiz_id: int) -> Quiz:
    quiz = db.scalar(select(Quiz).where(Quiz.id == quiz_id, Quiz.teacher_id == teacher_id))
    if quiz is None:
        raise HTTPException(404, "Quiz not found")
    return quiz


def _own_question(db: Session, teacher_id: int, question_id: int) -> Question:
    q = db.scalar(
        select(Question)
        .join(Quiz)
        .where(Question.id == question_id, Quiz.teacher_id == teacher_id)
    )
    if q is None:
        raise HTTPException(404, "Question not found")
    return q


@router.post("/generate")
def generate(data: QuizGenerateRequest, teacher: CurrentTeacher, db: DB) -> dict:
    try:
        return generate_quiz(db, teacher.id, data)
    except RuntimeError as exc:  # e.g. missing API key
        raise HTTPException(503, str(exc))
    except Exception:
        logger.exception("Quiz generation failed")
        raise HTTPException(502, "The language model request failed. Try again.")


@router.post("", status_code=201)
def save_quiz(data: QuizSave, teacher: CurrentTeacher, db: DB) -> dict:
    quiz = Quiz(teacher_id=teacher.id, title=data.title, topic=data.topic)
    for i, q in enumerate(data.questions):
        quiz.questions.append(
            Question(
                position=i,
                question_text=q.question,
                options=q.options,
                correct_index=q.correct_index,
                explanation=q.explanation,
                difficulty=q.difficulty,
                supporting_text=q.supporting_text,
                document_title=q.document,
                page_number=q.page,
                question_type=q.type,
                answer_text=q.answer_text,
            )
        )
    db.add(quiz)
    db.commit()
    return {"id": quiz.id, "title": quiz.title, "questions": len(quiz.questions)}


@router.get("")
def list_quizzes(teacher: CurrentTeacher, db: DB) -> list[dict]:
    quizzes = db.scalars(
        select(Quiz).where(Quiz.teacher_id == teacher.id).order_by(Quiz.created_at.desc())
    ).all()
    return [
        {
            "id": z.id,
            "title": z.title,
            "topic": z.topic,
            "created_at": z.created_at.isoformat(),
            "question_count": len(z.questions),
        }
        for z in quizzes
    ]


@router.get("/{quiz_id}")
def get_quiz(quiz_id: int, teacher: CurrentTeacher, db: DB) -> dict:
    quiz = _own_quiz(db, teacher.id, quiz_id)
    return {
        "id": quiz.id,
        "title": quiz.title,
        "topic": quiz.topic,
        "questions": [_question_dict(q) for q in quiz.questions],
    }


@router.delete("/{quiz_id}", status_code=204)
def delete_quiz(quiz_id: int, teacher: CurrentTeacher, db: DB) -> Response:
    db.delete(_own_quiz(db, teacher.id, quiz_id))
    db.commit()
    return Response(status_code=204)


@router.patch("/questions/{question_id}")
def update_question(
    question_id: int, data: QuestionUpdate, teacher: CurrentTeacher, db: DB
) -> dict:
    q = _own_question(db, teacher.id, question_id)
    q.question_text = data.question
    q.options = data.options
    q.correct_index = data.correct_index
    q.explanation = data.explanation
    q.answer_text = data.answer_text
    db.commit()
    return _question_dict(q)


@router.delete("/questions/{question_id}", status_code=204)
def delete_question(question_id: int, teacher: CurrentTeacher, db: DB) -> Response:
    db.delete(_own_question(db, teacher.id, question_id))
    db.commit()
    return Response(status_code=204)

@router.post("/questions/{question_id}/regenerate")
def regenerate(question_id: int, teacher: CurrentTeacher, db: DB) -> dict:
    q = _own_question(db, teacher.id, question_id)
    topic = q.quiz.topic if len(q.quiz.topic) >= 3 else q.question_text
    existing = [x.question_text for x in q.quiz.questions]

    try:
        new = regenerate_question(db, teacher.id, topic, q.difficulty, existing, q.question_type)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc))
    except Exception:
        logger.exception("Question regeneration failed")
        raise HTTPException(502, "The language model request failed. Try again.")

    if new is None:
        raise HTTPException(409, "Could not find a new question in your material for this topic.")

    q.question_text = new["question"]
    q.options = new["options"]
    q.correct_index = new["correct_index"]
    q.answer_text = new["answer_text"]
    q.explanation = new["explanation"]
    q.supporting_text = new["supporting_text"]
    q.document_title = new["document"]
    q.page_number = new["page"]
    db.commit()
    return _question_dict(q)

@router.get("/{quiz_id}/pdf")
def export_pdf(quiz_id: int, teacher: CurrentTeacher, db: DB, answers: bool = False) -> Response:
    quiz = _own_quiz(db, teacher.id, quiz_id)  # same ownership check as every other route
    pdf = build_quiz_pdf(quiz, with_answers=answers)
    name = re.sub(r"[^A-Za-z0-9]+", "_", quiz.title).strip("_") or "quiz"
    suffix = "_answer_key" if answers else ""
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{name}{suffix}.pdf"'},
    )
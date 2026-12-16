from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_teacher
from app.database.session import get_db
from app.models import Chapter, Subject, Teacher

router = APIRouter(prefix="/library", tags=["library"])


class ChapterCreate(BaseModel):
    subject_name: str = Field(min_length=1, max_length=100)
    chapter_title: str = Field(min_length=1, max_length=150)


@router.post("/chapters", status_code=201)
def create_chapter(
    data: ChapterCreate,
    teacher: Annotated[Teacher, Depends(get_current_teacher)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, int]:
    """Get-or-create the subject and chapter for this teacher."""
    subject = db.scalar(
        select(Subject).where(Subject.teacher_id == teacher.id, Subject.name == data.subject_name)
    )
    if subject is None:
        subject = Subject(teacher_id=teacher.id, name=data.subject_name)
        db.add(subject)
        db.flush()

    chapter = db.scalar(
        select(Chapter).where(Chapter.subject_id == subject.id, Chapter.title == data.chapter_title)
    )
    if chapter is None:
        chapter = Chapter(subject_id=subject.id, title=data.chapter_title)
        db.add(chapter)
        db.flush()

    db.commit()
    return {"subject_id": subject.id, "chapter_id": chapter.id}
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Teacher

def get_by_email(db: Session, email: str) -> Teacher | None:
    return db.scalar(select(Teacher).where(Teacher.email == email))

def create(db: Session, email: str, password_hash: str) -> Teacher:
    teacher = Teacher(email=email, password_hash=password_hash)
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return teacher

def get_by_id(db: Session, teacher_id: int) -> Teacher | None:
    return db.get(Teacher, teacher_id)
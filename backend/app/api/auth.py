from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.repositories import teacher_repository
from app.schemas.teacher import TeacherCreate, TeacherRead
from app.security.passwords import hash_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201, response_model=TeacherRead)
def register(data: TeacherCreate, db: Annotated[Session, Depends(get_db)]):
    email = data.email.lower()

    if teacher_repository.get_by_email(db, email):
        raise HTTPException(status_code=409, detail="Email already registered")

    return teacher_repository.create(db, email, hash_password(data.password))
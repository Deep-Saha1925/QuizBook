from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.deps import get_current_teacher
from app.database.session import get_db
from app.models import Teacher
from app.repositories import teacher_repository
from app.schemas.teacher import TeacherCreate, TeacherRead
from app.security.passwords import hash_password, verify_password
from app.security.tokens import create_access_token
from app.security.rate_limit import login_ip_limiter, login_pair_limiter

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201, response_model=TeacherRead)
def register(data: TeacherCreate, db: Annotated[Session, Depends(get_db)]):
    email = data.email.lower()
    if teacher_repository.get_by_email(db, email):
        raise HTTPException(status_code=409, detail="Email already registered")
    return teacher_repository.create(db, email, hash_password(data.password))


@router.post("/login")
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    # OAuth2 forms call the email field "username"
    teacher = teacher_repository.get_by_email(db, form.username.lower())
    if teacher is None or not verify_password(form.password, teacher.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return {"access_token": create_access_token(teacher.id), "token_type": "bearer"}


@router.get("/me", response_model=TeacherRead)
def me(current: Annotated[Teacher, Depends(get_current_teacher)]):
    return current
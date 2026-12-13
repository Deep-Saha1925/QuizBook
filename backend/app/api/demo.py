from typing import Annotated

from fastapi import APIRouter, Query

from app.schemas.demo import QuizRequest, QuizRequestReceipt

router = APIRouter(prefix="/demo", tags=["demo"])


# 1) PATH parameter: the value is part of the URL itself
@router.get("/hello/{name}")
def say_hello(name: str) -> dict[str, str]:
    return {"message": f"Hello, {name}!"}


# 2) QUERY parameters: they come after the ? in the URL
@router.get("/documents")
def list_documents(
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    search: str | None = None,
) -> dict:
    return {"limit": limit, "search": search, "documents": []}


# 3) REQUEST BODY: a JSON object validated by a Pydantic model
@router.post("/quiz-request", status_code=201)
def create_quiz_request(request: QuizRequest) -> QuizRequestReceipt:
    return QuizRequestReceipt(
        message=f"Would generate {request.num_questions} {request.difficulty} "
        f"{request.question_type} questions about '{request.topic}'.",
        received=request,
    )
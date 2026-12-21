from typing import Annotated, Literal
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_current_teacher
from app.database.session import get_db
from app.models import Teacher
from app.services.retrieval_service.retriever import search_chunks

router = APIRouter(prefix="/search", tags=["search"])


class SearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)
    top_k: int = Field(default=5, ge=1, le=20)
    min_similarity: float = Field(default=0.2, ge=0.0, le=1.0)
    document_ids: list[int] | None = None
    mode: Literal["hybrid", "vector"] = "hybrid"


@router.post("")
def search(
    data: SearchRequest,
    teacher: Annotated[Teacher, Depends(get_current_teacher)],
    db: Annotated[Session, Depends(get_db)],
) -> list[dict]:
    hits = search_chunks(
        db, teacher.id, data.query, data.top_k, data.min_similarity, data.document_ids,
        mode=data.mode,
    )
    return [
        {
            "chunk_id": h.chunk_id,
            "similarity": round(h.similarity, 3),
            "document": h.document_title,
            "page": h.page_number,
            "content": h.content,
        }
        for h in hits
    ]
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Chunk, Document, Page
from app.services.embedding_service.embedder import embed_texts

@dataclass
class RetrievedChunk:
    chunk_id: int
    content: str
    document_title: str
    page_number: int
    similarity: float


def search_chunks(
    db: Session,
    teacher_id: int,
    query: str,
    top_k: int = 5,
    min_similarity: float = 0.2,
    document_ids: list[int] | None = None,
) -> list[RetrievedChunk]:
    query_vec = embed_texts([query])[0]
    distance = Chunk.embedding.cosine_distance(query_vec)

    stmt = (
        select(Chunk, Page.page_number, Document.title, distance.label("distance"))
        .join(Page, Chunk.page_id == Page.id)
        .join(Document, Chunk.document_id == Document.id)
        .where(Chunk.teacher_id == teacher_id, Chunk.embedding.is_not(None))
        .order_by(distance)
        .limit(top_k)
    )
    if document_ids:
        stmt = stmt.where(Chunk.document_id.in_(document_ids))

    results = []
    for chunk, page_number, title, dist in db.execute(stmt):
        similarity = 1.0 - float(dist)
        if similarity >= min_similarity:
            results.append(
                RetrievedChunk(chunk.id, chunk.content, title, page_number, similarity)
            )
    return results
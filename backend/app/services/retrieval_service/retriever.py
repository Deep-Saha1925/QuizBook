import re
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Chunk, Document, Page
from app.services.embedding_service.embedder import embed_texts

from app.services.retrieval_service.reranker import rerank_chunks

POOL = 20     # candidates taken from each search before merging
RRF_K = 60    # standard constant for Reciprocal Rank Fusion


@dataclass
class RetrievedChunk:
    chunk_id: int
    content: str
    document_title: str
    page_number: int
    similarity: float


def _vector_ranked(db: Session, teacher_id: int, query_vec, document_ids) -> list[int]:
    """Chunk ids ordered by meaning (cosine distance)."""
    distance = Chunk.embedding.cosine_distance(query_vec)
    stmt = (
        select(Chunk.id)
        .where(Chunk.teacher_id == teacher_id, Chunk.embedding.is_not(None))
        .order_by(distance)
        .limit(POOL)
    )
    if document_ids:
        stmt = stmt.where(Chunk.document_id.in_(document_ids))
    return list(db.scalars(stmt))


def _keyword_ranked(db: Session, teacher_id: int, query: str, document_ids) -> list[int]:
    """Chunk ids ordered by full-text rank. Matches chunks containing ANY query word."""
    words = re.findall(r"[A-Za-z0-9]+", query.lower())  # letters/digits only: safe to embed in a tsquery
    if not words:
        return []
    tsq = func.to_tsquery("english", " | ".join(words))
    rank = func.ts_rank_cd(Chunk.content_tsv, tsq)
    stmt = (
        select(Chunk.id)
        .where(Chunk.teacher_id == teacher_id, Chunk.content_tsv.bool_op("@@")(tsq))
        .order_by(rank.desc())
        .limit(POOL)
    )
    if document_ids:
        stmt = stmt.where(Chunk.document_id.in_(document_ids))
    return list(db.scalars(stmt))


def search_chunks(
    db: Session,
    teacher_id: int,
    query: str,
    top_k: int = 5,
    min_similarity: float = 0.2,
    document_ids: list[int] | None = None,
    mode: str = "hybrid",  # "hybrid" or "vector"
    rerank: bool = False,
) -> list[RetrievedChunk]:
    query_vec = embed_texts([query])[0]

    # 1) two rankings of candidate chunk ids
    rankings = [_vector_ranked(db, teacher_id, query_vec, document_ids)]
    if mode == "hybrid":
        rankings.append(_keyword_ranked(db, teacher_id, query, document_ids))

    # 2) Reciprocal Rank Fusion: sum 1/(k + rank) over the rankings
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, chunk_id in enumerate(ranking, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (RRF_K + rank)
    if not scores:
        return []

    # 3) load the candidates with their real cosine similarity (teacher filter again)
    distance = Chunk.embedding.cosine_distance(query_vec)
    rows = db.execute(
        select(Chunk, Page.page_number, Document.title, distance.label("distance"))
        .join(Page, Chunk.page_id == Page.id)
        .join(Document, Chunk.document_id == Document.id)
        .where(
            Chunk.id.in_(list(scores)),
            Chunk.teacher_id == teacher_id,
            Chunk.embedding.is_not(None),
        )
    ).all()

    # 4) best fused score first; the similarity threshold still guards every result
    ranked = sorted(rows, key=lambda r: scores[r[0].id], reverse=True)
    candidates: list[RetrievedChunk] = []
    for chunk, page_number, title, dist in ranked:
        similarity = 1.0 - float(dist)
        if similarity >= min_similarity:
            candidates.append(RetrievedChunk(chunk.id, chunk.content, title, page_number, similarity))

    # 5) optional second stage: the cross-encoder re-orders the candidates
    if rerank:
        candidates = rerank_chunks(query, candidates)
    return candidates[:top_k]
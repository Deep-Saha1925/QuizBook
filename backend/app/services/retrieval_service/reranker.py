from functools import lru_cache
from typing import TYPE_CHECKING

from sentence_transformers import CrossEncoder
from app.services.retrieval_service.reranker import rerank_chunks

if TYPE_CHECKING:
    from app.services.retrieval_service.retriever import RetrievedChunk

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"


@lru_cache
def _model() -> CrossEncoder:
    return CrossEncoder(MODEL_NAME)  # loaded once, on first use


def rerank_chunks(query: str, chunks: list["RetrievedChunk"]) -> list["RetrievedChunk"]:
    """Return the same chunks, ordered by cross-encoder relevance (best first)."""
    if len(chunks) < 2:
        return chunks
    scores = _model().predict([(query, c.content) for c in chunks])
    ranked = sorted(zip(chunks, scores), key=lambda pair: pair[1], reverse=True)
    return [chunk for chunk, _ in ranked]
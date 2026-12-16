from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Chunk, Document
from app.services.chunking_service.chunker import chunk_text
from app.services.embedding_service.embedder import embed_texts


def index_document(db: Session, document: Document) -> int:
    """Chunk + embed every page and store the vectors. Returns the chunk count."""
    db.execute(delete(Chunk).where(Chunk.document_id == document.id))  # safe to re-run

    total = 0
    for page in document.pages:
        text = page.reviewed_text or page.raw_text
        pieces = chunk_text(text)
        if not pieces:
            continue
        vectors = embed_texts(pieces)
        for i, (content, vec) in enumerate(zip(pieces, vectors)):
            db.add(
                Chunk(
                    page_id=page.id,
                    document_id=document.id,
                    teacher_id=document.teacher_id,
                    chunk_index=i,
                    content=content,
                    embedding=vec,
                )
            )
        total += len(pieces)

    document.status = "indexed"
    db.commit()
    return total
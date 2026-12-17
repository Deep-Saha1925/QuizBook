import logging
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.api.deps import get_current_teacher
from app.core.config import get_settings
from app.database.session import get_db
from app.models import Chapter, Chunk, Document, Page, Subject, Teacher
from app.services.document_service.indexer import index_document
from app.services.ocr_service.ocr import extract_pages

router = APIRouter(prefix="/documents", tags=["documents"])
settings = get_settings()
logger = logging.getLogger(__name__)

# extension -> (file_type, required first bytes)
ALLOWED = {
    ".jpg": ("image", b"\xff\xd8"),
    ".jpeg": ("image", b"\xff\xd8"),
    ".png": ("image", b"\x89PNG"),
    ".pdf": ("pdf", b"%PDF"),
}


@router.post("/upload", status_code=201)
def upload_document(
    title: Annotated[str, Form(min_length=1, max_length=200)],
    chapter_id: Annotated[int, Form()],
    file: Annotated[UploadFile, File()],
    teacher: Annotated[Teacher, Depends(get_current_teacher)],
    db: Annotated[Session, Depends(get_db)],
) -> dict:
    # 1) the chapter must belong to THIS teacher
    chapter = db.scalar(
        select(Chapter)
        .join(Subject)
        .where(Chapter.id == chapter_id, Subject.teacher_id == teacher.id)
    )
    if chapter is None:
        raise HTTPException(404, "Chapter not found")

    # 2) validate the file: extension, size, and real file signature
    original_name = file.filename or "upload"
    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED:
        raise HTTPException(400, "Only .jpg, .jpeg, .png and .pdf files are allowed")
    file_type, signature = ALLOWED[ext]

    content = file.file.read()
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"File is larger than {settings.max_upload_mb} MB")
    if not content.startswith(signature):
        raise HTTPException(400, "File content does not match its extension")

    # 3) save under a random name (never trust the user's filename for the path)
    folder = Path(settings.upload_dir) / str(teacher.id)
    folder.mkdir(parents=True, exist_ok=True)
    stored_path = folder / f"{uuid4().hex}{ext}"
    stored_path.write_bytes(content)

    # 4) record the document
    document = Document(
        teacher_id=teacher.id,
        chapter_id=chapter.id,
        title=title,
        original_filename=original_name,
        stored_path=str(stored_path),
        file_type=file_type,
    )
    db.add(document)
    db.flush()

    # 5) OCR / text extraction, one Page row per page
    try:
        for number, (text, conf) in enumerate(extract_pages(str(stored_path), file_type), start=1):
            db.add(Page(document_id=document.id, page_number=number, raw_text=text, ocr_confidence=conf))
        db.flush()
        db.refresh(document)
        # 6) chunk -> embed -> store vectors
        chunk_count = index_document(db, document)
    except Exception:
        db.rollback()
        stored_path.unlink(missing_ok=True)
        logger.exception("Document processing failed")
        raise HTTPException(500, "Could not process the document")

    page_count = db.scalar(select(func.count()).select_from(Page).where(Page.document_id == document.id))
    return {
        "id": document.id,
        "title": document.title,
        "status": document.status,
        "pages": page_count,
        "chunks": chunk_count,
    }

CurrentTeacher = Annotated[Teacher, Depends(get_current_teacher)]
DB = Annotated[Session, Depends(get_db)]


class PageUpdate(BaseModel):
    text: str = Field(max_length=100_000)


def _own_document(db: Session, teacher_id: int, document_id: int) -> Document:
    doc = db.scalar(
        select(Document).where(Document.id == document_id, Document.teacher_id == teacher_id)
    )
    if doc is None:
        raise HTTPException(404, "Document not found")
    return doc


@router.get("")
def list_documents(teacher: CurrentTeacher, db: DB) -> list[dict]:
    docs = db.scalars(
        select(Document).where(Document.teacher_id == teacher.id).order_by(Document.id.desc())
    ).all()
    return [
        {"id": d.id, "title": d.title, "status": d.status, "pages": len(d.pages)}
        for d in docs
    ]


@router.get("/{document_id}/pages")
def get_pages(document_id: int, teacher: CurrentTeacher, db: DB) -> list[dict]:
    doc = _own_document(db, teacher.id, document_id)
    pages = sorted(doc.pages, key=lambda p: p.page_number)
    return [
        {
            "id": p.id,
            "page_number": p.page_number,
            "text": p.reviewed_text if p.reviewed_text is not None else p.raw_text,
            "ocr_confidence": p.ocr_confidence,
        }
        for p in pages
    ]


@router.put("/pages/{page_id}")
def update_page(page_id: int, data: PageUpdate, teacher: CurrentTeacher, db: DB) -> dict:
    page = db.scalar(
        select(Page)
        .join(Document)
        .where(Page.id == page_id, Document.teacher_id == teacher.id)
    )
    if page is None:
        raise HTTPException(404, "Page not found")
    page.reviewed_text = data.text
    page.document.status = "reviewed"  # edited but not yet re-indexed
    db.commit()
    return {"id": page.id, "status": "reviewed"}


@router.post("/{document_id}/reindex")
def reindex(document_id: int, teacher: CurrentTeacher, db: DB) -> dict:
    doc = _own_document(db, teacher.id, document_id)
    try:
        count = index_document(db, doc)
    except Exception:
        db.rollback()
        logger.exception("Re-index failed")
        raise HTTPException(500, "Could not re-index the document")
    return {"id": doc.id, "status": doc.status, "chunks": count}


@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int, teacher: CurrentTeacher, db: DB) -> Response:
    doc = _own_document(db, teacher.id, document_id)
    Path(doc.stored_path).unlink(missing_ok=True)  # remove the original file too
    db.delete(doc)  # pages and chunks are deleted by cascade
    db.commit()
    return Response(status_code=204)
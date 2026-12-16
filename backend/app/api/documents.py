import logging
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session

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
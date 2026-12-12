# QuizBook

**Turn your study material into quizzes.**

QuizBook is an educational platform for teachers. Teachers upload textbook
photos, scans, or PDFs; QuizBook extracts the text with OCR, indexes it using
embeddings and a vector database, and uses Retrieval-Augmented Generation (RAG)
to generate quizzes grounded in the teacher's own material, with source and
page references.

## Tech stack

- **Backend:** Python 3.12, FastAPI, Pydantic, SQLAlchemy 2.x, Alembic
- **Database:** PostgreSQL + pgvector (Docker Compose)
- **OCR:** Tesseract, pytesseract, PyMuPDF, OpenCV, Pillow
- **Embeddings:** Sentence Transformers (all-MiniLM-L6-v2)
- **LLM:** API-based, provider-agnostic
- **Frontend:** React + Vite

## Roadmap

- [x] Phase 1: Requirements, architecture, planning (in progress)
- [ ] Phase 2: Python environment, FastAPI intro
- [ ] Phase 3: PostgreSQL + pgvector with Docker
- [ ] Phase 4: Database design and SQLAlchemy
- [ ] Phase 5: Teacher authentication
- [ ] Phase 6: Image and PDF upload APIs
- [ ] Phase 7: Image processing and OCR
- [ ] Phase 8: PDF text extraction
- [ ] Phase 9: Cleaning, chunking, metadata
- [ ] Phase 10: Embeddings
- [ ] Phase 11: Vector storage (pgvector)
- [ ] Phase 12: Semantic search
- [ ] Phase 13: Manual RAG pipeline
- [ ] Phase 14: LLM integration
- [ ] Phase 15: Quiz generation + validation
- [ ] Phase 16: LangChain comparison
- [ ] Phase 17: Quiz persistence
- [ ] Phase 18: React frontend
- [ ] Phase 19: Frontend-backend integration
- [ ] Phase 20: Testing, security, deployment

## Status

Project skeleton created. No runnable code yet.
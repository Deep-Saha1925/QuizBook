# QuizBook

**Turn your study material into quizzes.**

Teachers upload textbook photos, scans or PDFs. QuizBook extracts the text (OCR),
indexes it with embeddings in PostgreSQL + pgvector, and uses Retrieval-Augmented
Generation (RAG) to create quizzes grounded in the teacher's own material, with
source and page references.

## How it works

Upload -> OCR / PDF text -> review & correct -> chunk -> embed (MiniLM, 384 dims)
-> pgvector. Quiz request -> embed query -> Top-K search (filtered by teacher) ->
LLM with retrieved chunks -> JSON -> Pydantic validation -> grounding + duplicate
checks -> saved quiz.

## Stack

FastAPI, SQLAlchemy 2, Alembic, PostgreSQL + pgvector (Docker), Tesseract,
OpenCV, PyMuPDF, Sentence Transformers, Gemini API (behind a swappable wrapper),
React + Vite.

## Setup (Windows, PowerShell)

Requirements: Python 3.12, Node 20+, Docker Desktop, Tesseract
(`winget install --id UB-Mannheim.TesseractOCR -e`).

1. Database settings: copy `.env.example` to `.env` in the project root and set
   a password.
2. Start the database: `docker compose up -d` (it listens on host port 5433).
3. Backend:
   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install torch --index-url https://download.pytorch.org/whl/cpu
   pip install -r requirements.txt
   copy .env.example .env      # then fill in DATABASE_URL, JWT_SECRET_KEY, GEMINI_API_KEY
   alembic upgrade head
   uvicorn app.main:app --reload
   ```
4. Frontend (second terminal):
   ```powershell
   cd frontend
   npm install
   npm run dev
   ```
5. Open http://localhost:5173 (API docs at http://127.0.0.1:8000/docs).

Generate a JWT secret with:
`python -c "import secrets; print(secrets.token_hex(32))"`

## Features

- [x] Teacher registration and login (Argon2 + JWT)
- [x] Image and PDF upload, OCR, direct PDF text extraction
- [x] OCR text review and re-indexing
- [x] Recursive chunking with overlap
- [x] Embeddings + pgvector semantic search with teacher isolation
- [x] LLM quiz generation with Pydantic validation and source grounding
- [x] Save, edit, delete quizzes; regenerate single questions
- [x] Retrieval evaluation script (Precision@K, Recall@K, MRR)
- [x] LangChain comparison
- [x] Tests, hybrid search, reranking, deployment
- [x] True/False, short-answer and fill-in-the-blank questions
- [x] PDF export (student copy and answer key)

## Experiments

`backend/experiments/` holds standalone demos: embeddings, OCR, chunking, LLM
calls, retrieval evaluation.

## Running everything in Docker

1. Fill in the root `.env` (see `.env.example`): database password, `JWT_SECRET_KEY`
   (at least 32 characters), `GEMINI_API_KEY`.
2. `docker compose up -d --build`
3. API: http://localhost:8000 (health check at `/health`; docs are disabled in production).
4. Frontend: `cd frontend && npm install && npm run dev` (set `VITE_API_URL` for a real server).

## Production checklist

- [ ] `ENVIRONMENT=production`, a long random `JWT_SECRET_KEY`
- [ ] `CORS_ORIGINS` set to the real frontend address only
- [ ] HTTPS via a reverse proxy
- [ ] Paid LLM key if using real student material
- [ ] Regular database backups (`pg_dump`)
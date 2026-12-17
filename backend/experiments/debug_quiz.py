import json
import re
import sys

from pydantic import ValidationError

from app.database.session import SessionLocal
from app.schemas.quiz import MCQ, QuizGenerateRequest
from app.services.generation_service.llm import generate
from app.services.generation_service.quiz_generator import (
    SYSTEM_PROMPT, _build_user_prompt, _norm, _parse,
)
from app.services.retrieval_service.retriever import search_chunks

TEACHER_ID = int(sys.argv[1]) if len(sys.argv) > 1 else 1
TOPIC = sys.argv[2] if len(sys.argv) > 2 else "binary search tree"

db = SessionLocal()

# STAGE 1: retrieval (threshold removed, so we see the real similarity scores)
print("=== STAGE 1: retrieval ===")
chunks = search_chunks(db, TEACHER_ID, TOPIC, top_k=8, min_similarity=0.0)
print(f"{len(chunks)} chunks found")
for c in chunks:
    print(f"  id={c.chunk_id} sim={c.similarity:.3f} page={c.page_number} | {c.content[:70]!r}")
if not chunks:
    sys.exit("No chunks at all: wrong teacher id, or nothing was indexed.")

# STAGE 2: raw LLM output
print("\n=== STAGE 2: raw LLM output ===")
req = QuizGenerateRequest(topic=TOPIC, num_questions=3, difficulty="easy")
result = generate(SYSTEM_PROMPT, _build_user_prompt(req, chunks), json_output=True)
print(result.text if result.text.strip() else "(EMPTY RESPONSE)")
print("tokens:", result.input_tokens, "in /", result.output_tokens, "out")

# STAGE 3: validation, one question at a time, with the reason for each failure
print("\n=== STAGE 3: validation ===")
try:
    items = _parse(result.text)
except json.JSONDecodeError as e:
    sys.exit(f"Invalid JSON: {e}")

by_id = {c.chunk_id: c for c in chunks}
for i, item in enumerate(items):
    try:
        q = MCQ.model_validate(item)
    except ValidationError as e:
        print(f"Q{i}: FAILED structure -> {e.errors()[0]['loc']} {e.errors()[0]['msg']}")
        continue
    chunk = by_id.get(q.source_chunk_id)
    if chunk is None:
        print(f"Q{i}: FAILED cites chunk {q.source_chunk_id}, which was not retrieved")
    elif _norm(q.supporting_text) not in _norm(chunk.content):
        print(f"Q{i}: FAILED supporting_text not found in chunk")
        print(f"     quoted : {q.supporting_text!r}")
        print(f"     chunk  : {chunk.content[:150]!r}")
    else:
        print(f"Q{i}: OK")
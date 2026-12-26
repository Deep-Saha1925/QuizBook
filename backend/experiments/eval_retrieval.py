import re
import sys

from sqlalchemy import select

from app.database.session import SessionLocal
from app.models import Chunk
from app.services.retrieval_service.retriever import search_chunks

TEACHER_ID = 1
K = 5

MODE = sys.argv[1] if len(sys.argv) > 1 else "hybrid"
RERANK = len(sys.argv) > 2 and sys.argv[2] == "rerank"

# EDIT THIS: queries about YOUR uploaded material.
# "keywords": a chunk is relevant if it contains ANY of these words/phrases.
TESTS = [
    {"query": "What is a binary search tree?", "keywords": ["binary search tree"]},
    {"query": "How does inorder traversal work?", "keywords": ["inorder"]},
    {"query": "What is the root of a tree?", "keywords": ["root"]},
    {"query": "When is a tree balanced?", "keywords": ["balanced"]},
]


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def is_relevant(content: str, keywords: list[str]) -> bool:
    c = norm(content)
    return any(norm(k) in c for k in keywords)


db = SessionLocal()
all_chunks = db.scalars(select(Chunk).where(Chunk.teacher_id == TEACHER_ID)).all()
print(f"Mode={MODE}. Teacher {TEACHER_ID} has {len(all_chunks)} chunks. K={K}\n")

precisions, recalls, rrs = [], [], []

for t in TESTS:
    total_relevant = sum(is_relevant(c.content, t["keywords"]) for c in all_chunks)
    hits = search_chunks(db, TEACHER_ID, t["query"], top_k=K, min_similarity=0.0, mode=MODE, rerank=RERANK)
    flags = [is_relevant(h.content, t["keywords"]) for h in hits]

    precision = sum(flags) / K
    recall = sum(flags) / total_relevant if total_relevant else 0.0
    first = next((i for i, f in enumerate(flags, start=1) if f), None)
    rr = 1 / first if first else 0.0

    precisions.append(precision)
    recalls.append(recall)
    rrs.append(rr)

    print(f"Q: {t['query']}")
    print(f"   relevant chunks in corpus: {total_relevant}")
    print(f"   top-{K} relevant? {['Y' if f else 'n' for f in flags]}")
    print(f"   P@{K}={precision:.2f}  R@{K}={recall:.2f}  RR={rr:.2f}")
    if total_relevant == 0:
        print("   WARNING: no chunk contains your keywords, so fix the keywords")
    print()

n = len(TESTS)
print("=" * 40)
print(f"Mean Precision@{K}: {sum(precisions) / n:.2f}")
print(f"Mean Recall@{K}:    {sum(recalls) / n:.2f}")
print(f"MRR:               {sum(rrs) / n:.2f}")
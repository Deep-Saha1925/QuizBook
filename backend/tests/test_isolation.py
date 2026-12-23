from app.database.session import SessionLocal
from app.models import Chapter, Chunk, Document, Page, Subject
from app.services.embedding_service.embedder import embed_texts

CONTENT = "A binary search tree keeps smaller values in the left subtree and larger values in the right subtree."


def seed_chunk(teacher_id: int) -> int:
    """Insert one real, embedded chunk owned by this teacher. Returns the document id."""
    db = SessionLocal()
    try:
        subject = Subject(teacher_id=teacher_id, name="CS")
        db.add(subject)
        db.flush()
        chapter = Chapter(subject_id=subject.id, title="Trees")
        db.add(chapter)
        db.flush()
        doc = Document(
            teacher_id=teacher_id, chapter_id=chapter.id, title="Trees", original_filename="t.pdf",
            stored_path="none", file_type="pdf", status="indexed",
        )
        db.add(doc)
        db.flush()
        page = Page(document_id=doc.id, page_number=1, raw_text=CONTENT)
        db.add(page)
        db.flush()
        db.add(
            Chunk(
                page_id=page.id, document_id=doc.id, teacher_id=teacher_id,
                chunk_index=0, content=CONTENT, embedding=embed_texts([CONTENT])[0],
            )
        )
        db.commit()
        return doc.id
    finally:
        db.close()


def test_search_never_returns_another_teachers_chunks(client, make_teacher):
    h1 = make_teacher("one@example.com")
    h2 = make_teacher("two@example.com")
    teacher1_id = client.get("/auth/me", headers=h1).json()["id"]
    doc_id = seed_chunk(teacher1_id)

    query = {"query": "What is a binary search tree?", "top_k": 5, "min_similarity": 0.0}

    # the owner finds it
    mine = client.post("/search", json=query, headers=h1)
    assert len(mine.json()) == 1

    # another teacher gets nothing, even with the threshold removed...
    assert client.post("/search", json=query, headers=h2).json() == []
    # ...and even when naming the other teacher's document id
    guess = client.post("/search", json={**query, "document_ids": [doc_id]}, headers=h2)
    assert guess.json() == []


QUIZ = {
    "title": "Trees quiz",
    "topic": "trees",
    "questions": [
        {
            "question": "What is the topmost node of a tree called?",
            "options": ["Root", "Leaf", "Branch", "Edge"],
            "correct_index": 0,
            "explanation": "The topmost node is the root.",
            "difficulty": "easy",
            "supporting_text": "The topmost node is called the root.",
            "document": "Trees",
            "page": 1,
        }
    ],
}


def test_quizzes_are_private_to_their_owner(client, make_teacher):
    h1 = make_teacher("one@example.com")
    h2 = make_teacher("two@example.com")

    quiz_id = client.post("/quizzes", json=QUIZ, headers=h1).json()["id"]
    question_id = client.get(f"/quizzes/{quiz_id}", headers=h1).json()["questions"][0]["id"]

    assert client.get(f"/quizzes/{quiz_id}", headers=h2).status_code == 404
    assert client.delete(f"/quizzes/{quiz_id}", headers=h2).status_code == 404
    assert client.get("/quizzes", headers=h2).json() == []

    edit = {"question": "Hacked question text", "options": ["a", "b", "c", "d"], "correct_index": 1}
    assert client.patch(f"/quizzes/questions/{question_id}", json=edit, headers=h2).status_code == 404
    assert client.delete(f"/quizzes/questions/{question_id}", headers=h2).status_code == 404

    # the owner's quiz is untouched
    still = client.get(f"/quizzes/{quiz_id}", headers=h1).json()
    assert still["questions"][0]["question"].startswith("What is the topmost")

def test_pdf_export_works_for_owner_only(client, make_teacher):
    h1 = make_teacher("one@example.com")
    h2 = make_teacher("two@example.com")
    quiz_id = client.post("/quizzes", json=QUIZ, headers=h1).json()["id"]

    for answers in ("false", "true"):
        r = client.get(f"/quizzes/{quiz_id}/pdf?answers={answers}", headers=h1)
        assert r.status_code == 200
        assert r.headers["content-type"] == "application/pdf"
        assert r.content.startswith(b"%PDF")

    assert client.get(f"/quizzes/{quiz_id}/pdf", headers=h2).status_code == 404
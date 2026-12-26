import pytest
from pydantic import ValidationError

from app.schemas.quiz import MCQ
from app.services.chunking_service.chunker import chunk_text

VALID = {
    "question": "What is the topmost node called?",
    "options": ["Root", "Leaf", "Branch", "Edge"],
    "correct_index": 0,
    "explanation": "It is the root.",
    "difficulty": "easy",
    "source_chunk_id": 1,
    "supporting_text": "The topmost node is called the root.",
}


def test_valid_mcq_is_accepted():
    assert MCQ.model_validate(VALID).correct_index == 0


def test_bad_mcqs_are_rejected():
    with pytest.raises(ValidationError):  # only 3 options
        MCQ.model_validate({**VALID, "options": ["a", "b", "c"]})
    with pytest.raises(ValidationError):  # correct_index out of range
        MCQ.model_validate({**VALID, "correct_index": 4})
    with pytest.raises(ValidationError):  # duplicate options
        MCQ.model_validate({**VALID, "options": ["Root", "root", "Leaf", "Edge"]})
    with pytest.raises(ValidationError):  # unknown difficulty
        MCQ.model_validate({**VALID, "difficulty": "impossible"})


TEXT = " ".join(f"Sentence number {i} talks about trees." for i in range(40))


def test_chunks_respect_the_size_limit():
    chunks = chunk_text(TEXT, chunk_size=200, overlap=0)
    assert len(chunks) > 1
    assert all(0 < len(c) <= 200 for c in chunks)


def test_overlap_repeats_the_end_of_the_previous_chunk():
    chunks = chunk_text(TEXT, chunk_size=200, overlap=50)
    assert chunks[0][-20:] in chunks[1]

from app.schemas.quiz import FillBlank, TrueFalse

COMMON = {
    "explanation": "Because the text says so.",
    "difficulty": "easy",
    "source_chunk_id": 1,
    "supporting_text": "The topmost node is called the root.",
}


def test_true_false_and_fill_blank_models():
    assert TrueFalse.model_validate(
        {**COMMON, "question": "The topmost node is called the leaf.", "correct_answer": False}
    ).correct_answer is False

    assert FillBlank.model_validate(
        {**COMMON, "question": "The topmost node is called the _____.", "answer": "root"}
    ).answer == "root"

    with pytest.raises(ValidationError):  # no blank in the sentence
        FillBlank.model_validate(
            {**COMMON, "question": "The topmost node is called the root.", "answer": "root"}
        )

from app.core.config import Settings

def test_production_refuses_weak_secret_and_wildcard_cors():
    base = dict(database_url="postgresql+psycopg://u:p@localhost/db", environment="production")
    with pytest.raises(ValidationError):  # secret too short
        Settings(_env_file=None, jwt_secret_key="short", **base)
    with pytest.raises(ValidationError):  # wildcard CORS
        Settings(_env_file=None, jwt_secret_key="x" * 40, cors_origins="*", **base)
    ok = Settings(_env_file=None, jwt_secret_key="x" * 40, **base)
    assert ok.environment == "production"

def test_reranker_puts_the_relevant_chunk_first():
    from app.services.retrieval_service.reranker import rerank_chunks
    from app.services.retrieval_service.retriever import RetrievedChunk

    chunks = [
        RetrievedChunk(1, "The French Revolution began in 1789.", "doc", 1, 0.3),
        RetrievedChunk(2, "A router connects different networks and forwards data packets.", "doc", 2, 0.3),
    ]
    assert rerank_chunks("What does a router do?", chunks)[0].chunk_id == 2
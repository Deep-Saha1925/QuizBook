from typing import Literal

from pydantic import BaseModel, Field, model_validator

Difficulty = Literal["easy", "medium", "hard"]


class QuizGenerateRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=200)
    num_questions: int = Field(default=5, ge=1, le=20)
    difficulty: Difficulty = "medium"
    document_ids: list[int] | None = None


class MCQ(BaseModel):
    """One multiple-choice question as the LLM must return it."""

    question: str = Field(min_length=10)
    options: list[str] = Field(min_length=4, max_length=4)
    correct_index: int = Field(ge=0, le=3)
    explanation: str = Field(min_length=5)
    difficulty: Difficulty
    source_chunk_id: int
    supporting_text: str = Field(min_length=10)

    @model_validator(mode="after")
    def options_must_be_distinct(self):
        if len({o.strip().lower() for o in self.options}) != 4:
            raise ValueError("options must be 4 distinct answers")
        return self

class QuestionIn(BaseModel):
    """A question as the frontend sends it back to be saved."""

    question: str = Field(min_length=5)
    options: list[str] = Field(min_length=4, max_length=4)
    correct_index: int = Field(ge=0, le=3)
    explanation: str = ""
    difficulty: Difficulty
    supporting_text: str = ""
    document: str = ""
    page: int | None = None


class QuizSave(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    topic: str = Field(default="", max_length=200)
    questions: list[QuestionIn] = Field(min_length=1, max_length=50)


class QuestionUpdate(BaseModel):
    question: str = Field(min_length=5)
    options: list[str] = Field(min_length=4, max_length=4)
    correct_index: int = Field(ge=0, le=3)
    explanation: str = ""
from typing import Literal

from pydantic import BaseModel, Field, model_validator

Difficulty = Literal["easy", "medium", "hard"]
QuestionType = Literal["mcq", "true_false", "short_answer", "fill_blank"]


class QuizGenerateRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=200)
    num_questions: int = Field(default=5, ge=1, le=20)
    difficulty: Difficulty = "medium"
    question_type: QuestionType = "mcq"
    document_ids: list[int] | None = None


# ---------- what the LLM must return, one model per question type ----------
class _Generated(BaseModel):
    question: str = Field(min_length=10)
    explanation: str = Field(min_length=5)
    difficulty: Difficulty
    source_chunk_id: int
    supporting_text: str = Field(min_length=10)


class MCQ(_Generated):
    options: list[str] = Field(min_length=4, max_length=4)
    correct_index: int = Field(ge=0, le=3)

    @model_validator(mode="after")
    def options_must_be_distinct(self):
        if len({o.strip().lower() for o in self.options}) != 4:
            raise ValueError("options must be 4 distinct answers")
        return self


class TrueFalse(_Generated):
    correct_answer: bool


class ShortAnswer(_Generated):
    answer: str = Field(min_length=1, max_length=300)


class FillBlank(ShortAnswer):
    @model_validator(mode="after")
    def must_contain_a_blank(self):
        if "___" not in self.question:
            raise ValueError("fill_blank question must contain a blank (_____)")
        return self


MODELS = {
    "mcq": MCQ,
    "true_false": TrueFalse,
    "short_answer": ShortAnswer,
    "fill_blank": FillBlank,
}


# ---------- what the frontend sends to save / edit ----------
class QuestionIn(BaseModel):
    type: QuestionType = "mcq"
    question: str = Field(min_length=5)
    options: list[str] = Field(default_factory=list, max_length=4)
    correct_index: int = Field(default=0, ge=0, le=3)
    answer_text: str = ""
    explanation: str = ""
    difficulty: Difficulty
    supporting_text: str = ""
    document: str = ""
    page: int | None = None

    @model_validator(mode="after")
    def check_shape(self):
        expected = {"mcq": 4, "true_false": 2}.get(self.type, 0)
        if len(self.options) != expected:
            raise ValueError(f"{self.type} needs exactly {expected} options")
        if self.type in ("short_answer", "fill_blank") and not self.answer_text.strip():
            raise ValueError("answer_text is required for this question type")
        if self.correct_index >= max(len(self.options), 1):
            raise ValueError("correct_index is out of range")
        return self


class QuizSave(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    topic: str = Field(default="", max_length=200)
    questions: list[QuestionIn] = Field(min_length=1, max_length=50)


class QuestionUpdate(BaseModel):
    question: str = Field(min_length=5)
    options: list[str] = Field(default_factory=list, max_length=4)
    correct_index: int = Field(default=0, ge=0, le=3)
    explanation: str = ""
    answer_text: str = ""

    @model_validator(mode="after")
    def check_shape(self):
        if len(self.options) not in (0, 2, 4):
            raise ValueError("options must have 0, 2 or 4 entries")
        if self.correct_index >= max(len(self.options), 1):
            raise ValueError("correct_index is out of range")
        return self
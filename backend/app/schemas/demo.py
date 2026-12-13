from typing import Literal

from pydantic import BaseModel, Field


class QuizRequest(BaseModel):
    """What a teacher sends when asking for a quiz (simplified demo version)."""

    topic: str = Field(min_length=3, max_length=100)
    num_questions: int = Field(default=10, ge=1, le=50)
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    question_type: Literal["mcq", "true_false", "short_answer", "fill_blank"] = "mcq"


class QuizRequestReceipt(BaseModel):
    """What the server sends back."""

    message: str
    received: QuizRequest
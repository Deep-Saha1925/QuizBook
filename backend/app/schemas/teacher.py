from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class TeacherCreate(BaseModel):
    """What a teacher sends to register."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TeacherRead(BaseModel):
    """What the API sends back. There is deliberately no password field."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    created_at: datetime
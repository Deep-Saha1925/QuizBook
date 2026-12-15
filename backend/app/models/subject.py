from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.chapter import Chapter
    from app.models.teacher import Teacher


class Subject(Base):
    __tablename__ = "subjects"
    __table_args__ = (
        UniqueConstraint("teacher_id", "name", name="uq_subject_teacher_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teachers.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(100))

    teacher: Mapped[Teacher] = relationship(back_populates="subjects")
    chapters: Mapped[list[Chapter]] = relationship(
        back_populates="subject", cascade="all, delete-orphan"
    )
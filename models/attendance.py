from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from datetime import datetime, timezone, date

from sqlalchemy import Index


from database.db import Base


class AttendanceSession(Base):
    __tablename__ = "attendance_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)

    classroom_id: Mapped[int] = mapped_column(ForeignKey("classrooms.id"))
    classroom = relationship("Classroom", back_populates="sessions")

    source: Mapped[str]
    date: Mapped[date]

    started_at: Mapped[datetime] = mapped_column(
    default=lambda: datetime.now(timezone.utc),
    nullable=False
)


    time_taken_seconds: Mapped[int | None]


class AttendanceRecord(Base):
    __tablename__ = "attendance_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    session_id: Mapped[int] = mapped_column(
        ForeignKey("attendance_sessions.id"),
        nullable=False
    )

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id"),
        nullable=False
    )

    status: Mapped[str]  # "P" or "A"

    confidence_score: Mapped[float | None]
    reason: Mapped[str | None]

    __table_args__ = (
    Index("idx_attendance_session", "session_id"),
    Index("idx_attendance_student", "student_id"),
)

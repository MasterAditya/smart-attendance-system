from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from datetime import datetime, timezone
from database.db import Base


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(primary_key=True)

    recipient_type: Mapped[str]  # "student" | "parent"
    recipient_ref: Mapped[int]  # student_id this notification relates to

    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id"),
        nullable=False,
    )

    session_id: Mapped[int | None] = mapped_column(
        ForeignKey("attendance_sessions.id"),
        nullable=True,
    )

    reason: Mapped[str]  # "ABSENT" | "OVERRIDE"

    channel: Mapped[str] = mapped_column(default="app")
    # "app" | "email"

    status: Mapped[str] = mapped_column(default="sent")
    # "sent" | "failed"

    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )

    # Relationships for easy querying
    classroom = relationship("Classroom")


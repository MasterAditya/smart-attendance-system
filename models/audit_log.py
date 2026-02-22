from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, Index
from datetime import datetime, timezone
from database.db import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    session_id: Mapped[int] = mapped_column(
        ForeignKey("attendance_sessions.id"),
        nullable=False
    )

    issue_type: Mapped[str]
    description: Mapped[str]
    severity: Mapped[str]

    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        Index("idx_audit_session", "session_id"),
    )

from typing import List, Dict
from sqlalchemy.orm import Session
from models.attendance import AttendanceSession, AttendanceRecord
from models.student import Student
from models.audit_log import AuditLog
from models.notification import Notification
from datetime import datetime, timezone, timedelta, date
from services.integrity_service import run_integrity_checks


def create_notification(
    db: Session,
    recipient_type: str,
    recipient_ref: int,
    classroom_id: int,
    reason: str,
    channel: str = "app",
    session_id: int | None = None,
):
    """Create a notification record.
    
    Args:
        recipient_type: "student" or "parent"
        recipient_ref: student_id this notification relates to
        classroom_id: classroom where the event occurred
        reason: "ABSENT" or "OVERRIDE"
        channel: "app" or "email"
        session_id: optional attendance session id
    """
    n = Notification(
        recipient_type=recipient_type,
        recipient_ref=recipient_ref,
        classroom_id=classroom_id,
        reason=reason,
        channel=channel,
        status="sent",  # simulated - always succeeds
        session_id=session_id,
    )
    db.add(n)



def finalize_attendance_session(
    db: Session,
    session: AttendanceSession,
    students: List[Student],
    present_student_ids: List[int],
    confidence_map: Dict[int, float] | None = None,
):
    
    for student in students:
        status = "P" if student.id in present_student_ids else "A"
        if status == "A":
            # Notify student via app when marked absent
            create_notification(
                db,
                recipient_type="student",
                recipient_ref=student.id,
                classroom_id=session.classroom_id,
                session_id=session.id,
                reason="ABSENT",
                channel="app",
            )

        record = AttendanceRecord(
            session_id=session.id,
            student_id=student.id,
            status=status,
            reason="Marked automatically" if status == "P" else "Absent",
        )
        db.add(record)

    # ✅ REAL duration
    # Handle naive datetime from DB by assuming UTC
    started_at = session.started_at
    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)
    
    duration_seconds = int(
        (datetime.now(timezone.utc) - started_at).total_seconds()
    )

    session.time_taken_seconds = duration_seconds

    db.commit()

    run_integrity_checks(db, session)


def override_attendance(
    db: Session,
    session: AttendanceSession,
    student_id: int,
    new_status: str,
    reason: str = "Manual override by faculty"
) -> None:
    record = (
        db.query(AttendanceRecord)
        .filter(
            AttendanceRecord.session_id == session.id,
            AttendanceRecord.student_id == student_id
        )
        .first()
    )

    if not record:
        raise ValueError("Attendance record not found")

    old_status = record.status

    if old_status == new_status:
        return  # no-op, nothing to override

    record.status = new_status
    record.reason = reason

    audit = AuditLog(
        session_id=session.id,
        issue_type="MANUAL_OVERRIDE",
        description=(
            f"Attendance overridden for student {student_id} "
            f"from {old_status} to {new_status}"
        ),
        severity="medium",
    )

    db.add(audit)

    # Notify student via app about the override
    create_notification(
        db,
        recipient_type="student",
        recipient_ref=student_id,
        classroom_id=session.classroom_id,
        session_id=session.id,
        reason="OVERRIDE",
        channel="app",
    )

    # Notify parent via email (simulated) about the override
    create_notification(
        db,
        recipient_type="parent",
        recipient_ref=student_id,
        classroom_id=session.classroom_id,
        session_id=session.id,
        reason="OVERRIDE",
        channel="email",
    )

    db.commit()

def get_dashboard_summary(db: Session):
    total_sessions = db.query(AttendanceSession).count()

    flagged_sessions = (
        db.query(AuditLog.session_id)
        .distinct()
        .count()
    )

    recent_sessions_raw = (
        db.query(AttendanceSession)
        .order_by(AttendanceSession.date.desc())
        .limit(5)
        .all()
    )

    recent_sessions = []

    for s in recent_sessions_raw:
        flags = (
            db.query(AuditLog)
            .filter(AuditLog.session_id == s.id)
            .count()
        )

        classroom_name = (
            s.classroom.name
            if s.classroom is not None
            else "Unknown"
        )

        recent_sessions.append({
            "session_id": s.id,
            "class_name": classroom_name,   # 🔴 THIS KEY NAME MATTERS
            "date": s.date,
            "source": s.source,
            "integrity_flags": flags,
        })



    seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)

    overrides_last_7_days = (
        db.query(AuditLog)
        .filter(AuditLog.issue_type == "MANUAL_OVERRIDE")
        .filter(AuditLog.created_at >= seven_days_ago)
        .count()
    )

    return {
        "total_sessions": total_sessions,
        "flagged_sessions": flagged_sessions,
        "recent_sessions": recent_sessions,
        "overrides_last_7_days": overrides_last_7_days
    }


def start_attendance_session(
    db: Session,
    classroom_id: int,
    source: str,
):
    session = AttendanceSession(
        classroom_id=classroom_id,
        source=source,
        date=date.today(),
        started_at=datetime.now(timezone.utc),  # ✅ Timer starts NOW
    )

    db.add(session)
    db.commit()
    db.refresh(session)
    return session





def get_session_students(db: Session, session_id: int):
    session = db.query(AttendanceSession).filter_by(id=session_id).first()
    if not session:
        return None

    students = (
        db.query(Student)
        .filter(Student.classroom_id == session.classroom_id)
        .all()
    )

    records = {
        r.student_id: r.status
        for r in db.query(AttendanceRecord)
        .filter_by(session_id=session_id)
        .all()
    }

    result = []
    for s in students:
        result.append({
            "student_id": s.id,
            "name": s.name,
            "status": records.get(s.id)
        })

    return result

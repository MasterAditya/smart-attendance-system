from typing import List, Tuple
from sqlalchemy.orm import Session
from models.attendance import AttendanceRecord
from models.attendance import AttendanceSession
from models.student import Student
from models.audit_log import AuditLog


def run_integrity_checks(
    db: Session,
    session: AttendanceSession
) -> None:
    issues: List[Tuple[str, str, str]] = []

    # Get total students in the classroom
    total_students = (
        db.query(Student)
        .filter(Student.classroom_id == session.classroom_id)
        .count()
    )

    # Get present count
    present_count = (
        db.query(AttendanceRecord)
        .filter(
            AttendanceRecord.session_id == session.id,
            AttendanceRecord.status == "P"
        )
        .count()
    )

    # 1. FAST_MARKING - time_taken_seconds < (total_students * 2)
    if (
        session.time_taken_seconds is not None
        and total_students > 0
        and session.time_taken_seconds < (total_students * 2)
    ):
        issues.append((
            "FAST_MARKING",
            "Attendance marked unusually fast",
            "medium"
        ))

    # 2. FULL_ATTENDANCE - present_count == total_students
    if total_students > 0 and present_count == total_students:
        issues.append((
            "FULL_ATTENDANCE",
            "100% attendance is statistically rare",
            "low"
        ))

    # 3. ZERO_ATTENDANCE - present_count == 0
    if total_students > 0 and present_count == 0:
        issues.append((
            "ZERO_ATTENDANCE",
            "Zero attendance is suspicious",
            "high"
        ))

    # 4. MANUAL_OVERRIDE - manual attendance session
    if session.source == "manual":
        issues.append((
            "MANUAL_OVERRIDE",
            "Manual attendance session recorded",
            "low"
        ))

    flagged_medium_or_higher = False
    for issue_type, desc, severity in issues:
        log = AuditLog(
            session_id=session.id,
            issue_type=issue_type,
            description=desc,
            severity=severity,
        )
        db.add(log)
        if severity in ("medium", "high"):
            flagged_medium_or_higher = True

    db.commit()

    # Note: Integrity flag notifications are Phase-7B+ scope
    # For now, only audit logs are created

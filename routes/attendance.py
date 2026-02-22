from fastapi import APIRouter, Depends, HTTPException
from fastapi import  Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from database.db import SessionLocal
from models.attendance import AttendanceSession, AttendanceRecord
from services.attendance_service import override_attendance
from models.audit_log import AuditLog
from models.student import Student



from services.attendance_service import finalize_attendance_session

from starlette.templating import Jinja2Templates
from starlette.requests import Request

from schemas.explainability import ExplainabilityResponse



templates = Jinja2Templates(directory="templates")

router = APIRouter(prefix="/attendance", tags=["Attendance"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/override")
def override_attendance_api(
    session_id: int,
    student_id: int,
    new_status: str,
    db: Session = Depends(get_db),
):
    session = (
        db.query(AttendanceSession)
        .filter(AttendanceSession.id == session_id)
        .first()
    )

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if new_status not in {"P", "A"}:
        raise HTTPException(status_code=400, detail="Invalid status")

    override_attendance(
        db=db,
        session=session,
        student_id=student_id,
        new_status=new_status,
    )

    return {"status": "Override applied"}

@router.get(
    "/explain/{session_id}",
    response_model=ExplainabilityResponse
)
def explain_attendance(
    session_id: int,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    session = (
        db.query(AttendanceSession)
        .filter(AttendanceSession.id == session_id)
        .first()
    )

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    records: List[AttendanceRecord] = (
        db.query(AttendanceRecord)
        .filter(AttendanceRecord.session_id == session.id)
        .all()
    )

    audits: List[AuditLog] = (
        db.query(AuditLog)
        .filter(AuditLog.session_id == session.id)
        .all()
    )

    return {
        "session": {
            "id": session.id,
            "class_name": session.class_name,
            "date": session.date,
            "source": session.source,
            "time_taken_seconds": session.time_taken_seconds,
        },
        "attendance": [
            {
                "student_id": r.student_id,
                "status": r.status,
                "reason": r.reason,
                "confidence_score": r.confidence_score,
            }
            for r in records
        ],
        "integrity_logs": [
            {
                "issue_type": a.issue_type,
                "description": a.description,
                "severity": a.severity,
            }
            for a in audits
        ],
    }

@router.get("/explain/{session_id}/view")
def explain_attendance_view(
    request: Request,
    session_id: int,
    db: Session = Depends(get_db),
):
    session = (
        db.query(AttendanceSession)
        .filter(AttendanceSession.id == session_id)
        .first()
    )

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    records = (
        db.query(AttendanceRecord)
        .filter(AttendanceRecord.session_id == session.id)
        .all()
    )

    audits = (
        db.query(AuditLog)
        .filter(AuditLog.session_id == session.id)
        .all()
    )
    return templates.TemplateResponse(
        "explainability.html",
        {
            "request": request,
            "session": session,
            "records": records,
            "audits": audits,
        },
    )


@router.post("/mark")
async def mark_attendance(
    request: Request,
    db: Session = Depends(get_db),
):
    form = await request.form()

    raw_session_id = form.get("session_id")
    if raw_session_id is None or not isinstance(raw_session_id, str):
        raise HTTPException(status_code=400, detail="Invalid session_id")

    session_id = int(raw_session_id)

    # ✅ THIS WAS MISSING
    session = (
        db.query(AttendanceSession)
        .filter(AttendanceSession.id == session_id)
        .first()
    )

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    students = (
        db.query(Student)
        .filter(Student.classroom_id == session.classroom_id)
        .all()
    )

    present_student_ids: list[int] = []
    for s in students:
        if form.get(f"attendance_{s.id}") == "P":
            present_student_ids.append(s.id)

    finalize_attendance_session(
        db=db,
        session=session,
        students=students,
        present_student_ids=present_student_ids,
    )

    return RedirectResponse(
        f"/attendance/explain/{session.id}/view",
        status_code=303,
    )

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request, Form
from fastapi.responses import RedirectResponse
from fastapi.responses import JSONResponse

from sqlalchemy.orm import Session

from services.attendance_service import start_attendance_session

from models.attendance import AttendanceSession
from models.notification import Notification
from models.student import Student
from models.classroom import Classroom


from database.db import SessionLocal
from schemas.dashboard import (
    DashboardSummaryResponse,
    StudentStatusItem,
)
from services.attendance_service import (
    get_dashboard_summary as get_dashboard_summary_service,
    start_attendance_session,
    get_session_students as get_session_students_service,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
templates = Jinja2Templates(directory="templates")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/summary", response_model=DashboardSummaryResponse)
def dashboard_summary(
    db: Session = Depends(get_db),
) -> DashboardSummaryResponse:
    return DashboardSummaryResponse(**get_dashboard_summary_service(db))


@router.post("/session/start")
def start_session(
    classroom_id: int = Form(...),
    source: str = Form(...),
    db: Session = Depends(get_db),
):
    session = start_attendance_session(
        db,
        classroom_id=classroom_id,
        source=source,
    )

    return RedirectResponse(
        f"/dashboard/session/{session.id}/students-ui",
        status_code=303,
    )




@router.get(
    "/session/{session_id}/students",
    response_model=list[StudentStatusItem],
)
def session_students(
    session_id: int,
    db: Session = Depends(get_db),
) -> list[StudentStatusItem]:
    students = get_session_students_service(db, session_id)
    if students is None:
        raise HTTPException(status_code=404, detail="Session not found")

    return [StudentStatusItem(**s) for s in students]

@router.get("/session/start-ui", response_class=HTMLResponse)
def start_session_ui(
    request: Request,
    db: Session = Depends(get_db),
):
    classrooms = db.query(Classroom).order_by(Classroom.name).all()

    return templates.TemplateResponse(
        "start_session.html",
        {
            "request": request,
            "classrooms": classrooms,
        },
    )


@router.get("/session/{session_id}/students-ui", response_class=HTMLResponse)
def mark_attendance_ui(
    request: Request,
    session_id: int,
    db: Session = Depends(get_db),
):
    session = db.query(AttendanceSession).filter(
        AttendanceSession.id == session_id
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    students = db.query(Student).filter(
    Student.classroom_id == session.classroom_id
).all()


    return templates.TemplateResponse(
        "mark_attendance.html",
        {
            "request": request,
            "session_id": session_id,
            "source": session.source,
            "students": students,
        },
    )

@router.get("/notifications", response_class=HTMLResponse)
def notification_center(
    request: Request,
    db: Session = Depends(get_db),
):
    # Query notifications with student and classroom data
    notifications_raw = (
        db.query(Notification)
        .order_by(Notification.created_at.desc())
        .all()
    )

    # Build enriched notification list with student and classroom names
    notifications = []
    for n in notifications_raw:
        student = db.query(Student).filter(Student.id == n.recipient_ref).first()
        classroom = db.query(Classroom).filter(Classroom.id == n.classroom_id).first()
        
        notifications.append({
            "id": n.id,
            "student_name": student.name if student else "Unknown",
            "classroom_name": classroom.name if classroom else "Unknown",
            "recipient_type": n.recipient_type,
            "reason": n.reason,
            "channel": n.channel,
            "status": n.status,
            "created_at": n.created_at,
        })

    return templates.TemplateResponse(
        "notifications.html",
        {
            "request": request,
            "notifications": notifications,
        },
    )



@router.get("/ui", response_class=HTMLResponse)
def dashboard_ui(
    request: Request,
    db: Session = Depends(get_db),
):
    summary = get_dashboard_summary_service(db)

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "summary": summary,
        }
    )
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request, Form
from sqlalchemy.exc import IntegrityError

import os

from sqlalchemy.orm import Session

from database.db import SessionLocal
from models.classroom import Classroom
from models.student import Student

router = APIRouter(prefix="/classrooms", tags=["Classrooms"])
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------------
# Classroom List + Create UI
# -----------------------------
@router.get("/ui", response_class=HTMLResponse)
def classrooms_ui(request: Request, db: Session = Depends(get_db)):
    classrooms = db.query(Classroom).order_by(Classroom.name).all()
    return templates.TemplateResponse(
        "classrooms.html",
        {"request": request, "classrooms": classrooms},
    )


@router.post("/create")
def create_classroom(
    name: str = Form(...),
    semester: str = Form(...),
    subject: str = Form(...),
    faculty_name: str = Form(...),
    db: Session = Depends(get_db),
):
    classroom = Classroom(
        name=name,
        semester=semester,
        subject=subject,
        faculty_name=faculty_name,
    )
    db.add(classroom)
    db.commit()

    return RedirectResponse("/classrooms/ui", status_code=303)


@router.post("/{classroom_id}/delete")
def delete_classroom(
    classroom_id: int,
    db: Session = Depends(get_db),
):
    classroom = db.query(Classroom).filter_by(id=classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")

    # ✅ PROTECTION — MUST BE INSIDE THIS FUNCTION
    if classroom.students or classroom.sessions:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete classroom with students or sessions"
        )

    db.delete(classroom)
    db.commit()

    return RedirectResponse("/classrooms/ui", status_code=303)




# -----------------------------
# Student Management
# -----------------------------
@router.get("/{classroom_id}/students", response_class=HTMLResponse)
def students_ui(
    classroom_id: int,
    request: Request,
    error: str | None = None,
    db: Session = Depends(get_db),
):
    classroom = db.query(Classroom).filter_by(id=classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")

    students = (
        db.query(Student)
        .filter(Student.classroom_id == classroom_id)
        .order_by(Student.roll_number)
        .all()
    )

    return templates.TemplateResponse(
        "students.html",
        {
            "request": request,
            "classroom": classroom,
            "students": students,
            "error": error,
        },
    )


@router.post("/{classroom_id}/students/add")
def add_student(
    classroom_id: int,
    roll_number: int = Form(...),
    registration_number: str = Form(...),
    name: str = Form(...),
    email: str | None = Form(None),
    db: Session = Depends(get_db),
):
    student = Student(
        roll_number=roll_number,
        registration_number=registration_number,
        name=name,
        email=email,
        classroom_id=classroom_id,
    )

    try:
        db.add(student)
        db.commit()
    except IntegrityError as e:
        db.rollback()

        if "uq_student_roll_per_class" in str(e.orig):
            error = "Roll number already exists in this class"
        elif "uq_student_registration" in str(e.orig):
            error = "Registration number already exists"
        else:
            error = "Duplicate entry detected"

        return JSONResponse(status_code=400, content={"error": error})

    return JSONResponse(
        status_code=200,
        content={"success": True},
    )


@router.post("/students/{student_id}/delete")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
):
    student = db.query(Student).filter_by(id=student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    classroom_id = student.classroom_id
    db.delete(student)
    db.commit()

    return RedirectResponse(
        f"/classrooms/{classroom_id}/students",
        status_code=303,
    )

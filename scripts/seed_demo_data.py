from typing import List
from sqlalchemy.orm import Session
from datetime import date

from database.db import SessionLocal
from models.user import User
from models.student import Student
from models.attendance import AttendanceSession, AttendanceRecord



def seed():
    db: Session = SessionLocal()

    # Faculty
    faculty = User(name="Demo Faculty", email="faculty@demo.com")
    db.add(faculty)
    db.commit()
    db.refresh(faculty)

    # Students
    students: List[Student] = []

    for i in range(1, 6):
        student = Student(
            roll_no=f"S{i:03}",
            name=f"Student {i}",
            class_name="CS-A",
        )
        students.append(student)
        db.add(student)

    db.commit()

    # Attendance Session
    session = AttendanceSession(
        class_name="CS-A",
        date=date.today(),
        marked_by_user_id=faculty.id,
        source="manual",
        total_students=len(students),
        time_taken_seconds=8,
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    # Attendance Records
    for s in students:
        record = AttendanceRecord(
            session_id=session.id,
            student_id=s.id,
            status="P" if s.id % 2 == 0 else "A",
            reason="Demo seed",
        )
        db.add(record)

    db.commit()
    db.close()

    print("✅ Demo data seeded successfully")


if __name__ == "__main__":
    seed()

# models/classroom.py
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.db import Base

class Classroom(Base):
    __tablename__ = "classrooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    semester: Mapped[str]
    subject: Mapped[str]
    faculty_name: Mapped[str]

    students = relationship("Student", back_populates="classroom")
    sessions = relationship("AttendanceSession", back_populates="classroom")

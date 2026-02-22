from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, UniqueConstraint
from database.db import Base

class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)

    roll_number: Mapped[int] = mapped_column(nullable=False)
    registration_number: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str | None] = mapped_column(String, nullable=True)

    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id"),
        nullable=False
    )

    classroom = relationship("Classroom", back_populates="students")

    __table_args__ = (
        UniqueConstraint(
            "classroom_id",
            "roll_number",
            name="uq_student_roll_per_class"
        ),
        UniqueConstraint(
            "registration_number",
            name="uq_student_registration"
        ),
    )

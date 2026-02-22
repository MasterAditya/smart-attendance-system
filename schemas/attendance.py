from pydantic import BaseModel
from typing import List


class MarkAttendanceRequest(BaseModel):
    session_id: int
    present_student_ids: List[int]

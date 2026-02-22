from typing import List, Optional
from pydantic import BaseModel
from datetime import date


class SessionInfo(BaseModel):
    id: int
    class_name: str
    date: date
    source: str
    time_taken_seconds: Optional[int]


class AttendanceItem(BaseModel):
    student_id: int
    status: str
    reason: Optional[str]
    confidence_score: Optional[float]


class IntegrityItem(BaseModel):
    issue_type: str
    description: str
    severity: str


class ExplainabilityResponse(BaseModel):
    session: SessionInfo
    attendance: List[AttendanceItem]
    integrity_logs: List[IntegrityItem]

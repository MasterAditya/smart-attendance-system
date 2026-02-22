from typing import List, Optional
from pydantic import BaseModel
from datetime import date


class RecentSessionItem(BaseModel):
    session_id: int
    class_name: str
    date: date
    source: str
    integrity_flags: int


class DashboardSummaryResponse(BaseModel):
    total_sessions: int
    flagged_sessions: int
    recent_sessions: List[RecentSessionItem]
    overrides_last_7_days: int


class StartSessionRequest(BaseModel):
    classroom_id: int
    source: str



class StartSessionResponse(BaseModel):
    session_id: int
    status: str


class StudentStatusItem(BaseModel):
    student_id: int
    name: str
    status: Optional[str]

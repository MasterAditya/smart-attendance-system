from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import os
import uuid

from database.db import SessionLocal
from models.student import Student
from models.attendance import AttendanceSession
from services.ai_service import detect_faces_in_image

router = APIRouter(prefix="/ai", tags=["AI"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/detect-faces/{session_id}")
async def ai_detect_faces(
    session_id: int,
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    AI-powered face detection endpoint.
    Uploads an image and returns detected students.
    """
    # Validate session
    session = db.query(AttendanceSession).filter(
        AttendanceSession.id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Save uploaded image
    upload_dir = "static/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_ext = image.filename.split(".")[-1] if "." in image.filename else "jpg"
    filename = f"ai_scan_{session_id}_{uuid.uuid4().hex[:8]}.{file_ext}"
    filepath = os.path.join(upload_dir, filename)
    
    with open(filepath, "wb") as f:
        content = await image.read()
        f.write(content)
    
    # Get students for this session's classroom
    students = db.query(Student).filter(
        Student.classroom_id == session.classroom_id
    ).all()
    
    student_list = [{"id": s.id, "name": s.name} for s in students]
    
    # Run AI detection (simulated)
    result = detect_faces_in_image(filepath, student_list)
    result["image_path"] = f"/static/uploads/{filename}"
    
    return JSONResponse(content=result)


@router.get("/status")
def ai_status():
    """Check if AI service is available."""
    return {
        "status": "active",
        "model": "FaceNet-LPU-v1.0 (Simulated)",
        "capabilities": ["face_detection", "face_recognition", "attendance_marking"]
    }
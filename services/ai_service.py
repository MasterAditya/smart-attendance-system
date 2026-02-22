import random
from typing import List, Dict

def analyze_attendance_image(image_path: str) -> dict:
    """
    Simulated AI analysis of an uploaded image.
    Returns:
    {
        "confidence_score": float,
        "reason": str
    }
    """
    # Simulate AI confidence based on file existence
    confidence = random.uniform(0.75, 0.98)
    return {
        "confidence_score": round(confidence, 2),
        "reason": "Face detected in uploaded image"
    }


def detect_faces_in_image(image_path: str, students: List[dict]) -> Dict[str, any]:
    """
    Simulated AI face recognition system.
    In a real system, this would use OpenCV/dlib/face_recognition library.
    
    Returns detected students with confidence scores.
    """
    detected_students = []
    
    # Simulate: randomly detect 60-90% of students as present
    detection_rate = random.uniform(0.6, 0.9)
    
    for student in students:
        if random.random() < detection_rate:
            confidence = random.uniform(0.78, 0.99)
            detected_students.append({
                "student_id": student["id"],
                "student_name": student["name"],
                "status": "P",
                "confidence_score": round(confidence, 2),
                "reason": f"Face matched with {round(confidence * 100, 1)}% confidence"
            })
        else:
            detected_students.append({
                "student_id": student["id"],
                "student_name": student["name"],
                "status": "A",
                "confidence_score": 0.0,
                "reason": "Face not detected in image"
            })
    
    total_present = sum(1 for s in detected_students if s["status"] == "P")
    
    return {
        "success": True,
        "total_faces_detected": total_present,
        "total_students": len(students),
        "detection_method": "AI Face Recognition (Simulated)",
        "model_version": "FaceNet-LPU-v1.0",
        "students": detected_students
    }

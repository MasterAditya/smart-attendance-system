# 🎓 Smart AI-Enabled Attendance Management System

> **LPU Campus Management System** - A Python-based web application for smart attendance tracking with AI-powered face recognition

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.128-green.svg)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📋 Project Overview

This is a **Smart Attendance Management System** developed as part of the Python and Full Stack course project. The system enables faculty to mark attendance through:

- ✅ **One-click manual marking** via web interface
- ✅ **AI-powered face recognition** for automated attendance
- ✅ **Real-time notifications** to students and parents (simulated)
- ✅ **Complete audit trail** for transparency and accountability

### 🎯 Key Objectives

1. Simplify attendance marking for faculty
2. Provide AI assistance without blind automation
3. Maintain complete transparency and explainability
4. Enable real-time absence detection and notifications

---

## ✨ Features

### Core Features
| Feature | Description |
|---------|-------------|
| 📝 **Manual Attendance** | One-click toggle for Present/Absent |
| 🤖 **AI Face Recognition** | Upload classroom photo for automatic detection |
| 📊 **Dashboard** | KPI cards showing sessions, flags, and overrides |
| 🔔 **Notifications** | Simulated alerts to students and parents |
| 🔍 **Explainability** | Per-session breakdown of attendance decisions |
| 🛡️ **Integrity Checks** | Detect suspicious patterns (fast marking, bulk changes) |
| 📜 **Audit Logs** | Immutable record of all overrides and anomalies |

### AI Capabilities
- **Face Detection**: Simulated AI model (FaceNet-LPU-v1.0)
- **Confidence Scoring**: Each detection comes with 0-100% confidence
- **Reason Tracking**: Every AI decision is explainable
- **Human Override**: Faculty can always correct AI decisions

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **Backend** | FastAPI (Python) |
| **Database** | SQLite + SQLAlchemy 2.0 |
| **Frontend** | Jinja2 Templates + TailwindCSS |
| **AI Service** | Simulated Face Recognition |
| **Language** | Python 3.10+ |

---

## 📁 Project Structure

```
smart-attendance-system/
├── main.py                 # FastAPI application entry point
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
│
├── database/
│   └── db.py               # Database connection & session
│
├── models/                 # SQLAlchemy ORM models
│   ├── attendance.py       # AttendanceSession, AttendanceRecord
│   ├── student.py          # Student model
│   ├── classroom.py        # Classroom model
│   ├── audit_log.py        # AuditLog for integrity
│   └── notification.py     # Notification model
│
├── routes/                 # API endpoints
│   ├── attendance.py       # Attendance marking & explainability
│   ├── dashboard.py        # Dashboard & session management
│   ├── ai.py               # AI face detection endpoints
│   ├── classroom.py        # Classroom CRUD
│   └── student.py          # Student management
│
├── services/               # Business logic
│   ├── ai_service.py       # AI face recognition (simulated)
│   ├── attendance_service.py
│   ├── integrity_service.py
│   └── notification_service.py
│
├── templates/              # Jinja2 HTML templates
│   ├── base.html           # Base layout
│   ├── dashboard.html      # Faculty dashboard
│   ├── mark_attendance.html # Attendance marking page
│   ├── start_session.html  # Session creation
│   └── explainability.html # Decision explanation view
│
├── static/
│   ├── css/style.css
│   ├── js/
│   └── uploads/            # AI image uploads
│
└── scripts/
    └── seed_demo_data.py   # Demo data generator
```

---

## 🚀 How to Run

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/smart-attendance-system.git
cd smart-attendance-system

# 2. Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Seed demo data
python -m scripts.seed_demo_data

# 5. Start the server
uvicorn main:app --reload
```

### Access the Application

| URL | Description |
|-----|-------------|
| http://127.0.0.1:8000/dashboard/ui | Faculty Dashboard |
| http://127.0.0.1:8000/dashboard/session/start-ui | Start New Session |
| http://127.0.0.1:8000/docs | API Documentation (Swagger) |
| http://127.0.0.1:8000/ai/status | AI Service Status |

---

## 📸 Screenshots & Workflow

### 1. Faculty Dashboard
- View total sessions, flagged sessions, and recent overrides
- Quick access to start new attendance session
- AI status indicator showing model availability

### 2. Start Attendance Session
- Select classroom from dropdown
- Choose mode: **Manual** or **AI Face Recognition**
- Modern card-based UI for mode selection

### 3. Mark Attendance (Manual Mode)
- Toggle switches for each student (Present/Absent)
- Optional: Upload image for AI-assisted marking
- Timer showing session duration

### 4. Mark Attendance (AI Mode)
- Prominent purple AI interface
- Upload classroom photo
- Click "Run AI Detection" for automatic marking
- Review and adjust before final submission

### 5. Explainability View
- Per-student breakdown of attendance decision
- Confidence scores for AI-detected students
- Integrity warnings if any anomalies detected

---

## 🤖 AI Face Recognition

### How It Works

1. **Image Upload**: Faculty uploads classroom photo (JPG/PNG)
2. **Face Detection**: AI service processes the image
3. **Student Matching**: Detected faces matched with enrolled students
4. **Confidence Scoring**: Each match gets a confidence score (78-99%)
5. **Auto-Mark**: Students with detected faces marked as Present
6. **Human Review**: Faculty reviews and can override any decision

### API Endpoints

```
POST /ai/detect-faces/{session_id}  - Upload image and detect faces
GET  /ai/status                      - Check AI service status
```

### Sample Response

```json
{
  "success": true,
  "total_faces_detected": 8,
  "total_students": 10,
  "model_version": "FaceNet-LPU-v1.0",
  "students": [
    {
      "student_id": 1,
      "student_name": "John Doe",
      "status": "P",
      "confidence_score": 0.94,
      "reason": "Face matched with 94.0% confidence"
    }
  ]
}
```

---

## 🔍 Explainability & Integrity

### Why Explainability Matters

Every attendance decision is traceable:
- **Who** marked it (faculty/AI)
- **When** it was marked
- **Why** (manual selection / AI detection with confidence)
- **Any changes** (overrides logged in audit trail)

### Integrity Checks

| Check | Description |
|-------|-------------|
| Fast Marking | Flags if all students marked in < 10 seconds |
| Bulk Override | Flags if > 50% attendance changed at once |
| Pattern Detection | Identifies suspicious attendance patterns |

---

## 📚 Python Concepts Used

- **FastAPI**: Modern async web framework with automatic OpenAPI docs
- **SQLAlchemy 2.0**: Type-safe ORM with relationship mapping
- **Pydantic**: Data validation and serialization
- **Jinja2**: Server-side templating
- **Type Hints**: Full type annotation for better code quality
- **Dependency Injection**: FastAPI's Depends() for database sessions

---

## 🎓 Course Information

- **Course**: Python and Full Stack
- **Institution**: Lovely Professional University (LPU)
- **Project**: Smart AI-Enabled Campus Management System

---

## 📝 License

This project is created for educational purposes as part of the LPU curriculum.

---

## 🤝 Contributing

Feel free to fork this repository and submit pull requests for any improvements.

---

**Happy Learning! 🚀**
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from routes.classroom import router as classroom_router


from database.db import Base, engine
import models  # noqa: F401  # required to register all ORM models
import models.classroom  # noqa
import models.student    # noqa
import models.attendance # noqa
import models.audit_log  # noqa
import models.notification  # noqa

from routes.attendance import router as attendance_router
from routes.dashboard import router as dashboard_router
from routes.ai import router as ai_router




app = FastAPI(
    title="Smart Attendance System",
    version="1.0.0",
)
app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(classroom_router)


# Create DB tables after models are loaded
Base.metadata.create_all(bind=engine)

# Routers
app.include_router(attendance_router)
app.include_router(dashboard_router)
app.include_router(ai_router)


@app.get("/")
def health_check():
    return {"status": "Smart Attendance System running"}

from fastapi import FastAPI

from app.routes import attendance
from app.routes import employee
from app.routes import face
from app.routes import leave
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(attendance.router)
app.include_router(employee.router)
app.include_router(face.router)
app.include_router(
    leave.router,
    prefix="/leave",
    tags=["Leave Management"]
)

@app.get("/")
def home():
    return {"message": "Employee Attendance Backend Running"}
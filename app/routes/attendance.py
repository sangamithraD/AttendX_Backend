from fastapi import APIRouter
import csv
import os

router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"]
)

ATTENDANCE_CSV = "data/attendance.csv"


@router.get("/")
def get_attendance():
    records = []

    if not os.path.exists(ATTENDANCE_CSV):
        return records

    with open(ATTENDANCE_CSV, "r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            records.append({
                "employee_id": row.get("employee_id", ""),
                "date":        row.get("date", ""),
                "time":        row.get("time", ""),
                "status":      row.get("status", "Present"),
            })

    return records
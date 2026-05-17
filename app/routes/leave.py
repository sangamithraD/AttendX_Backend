# app/routes/leave.py

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import pandas as pd
import os
from uuid import uuid4

router = APIRouter()

LEAVE_FILE = "data/leave_requests.csv"


# =========================
# Models
# =========================

class LeaveRequest(BaseModel):
    employee_id: str
    from_date: str
    to_date: str
    reason: str


class LeaveAction(BaseModel):
    status: str   # approved / rejected


# =========================
# Create leave request
# =========================

@router.post("/request")
def create_leave_request(request: LeaveRequest):

    if not os.path.exists(LEAVE_FILE):
        df = pd.DataFrame(columns=[
            "request_id",
            "employee_id",
            "from_date",
            "to_date",
            "reason",
            "status"
        ])
        df.to_csv(LEAVE_FILE, index=False)

    df = pd.read_csv(LEAVE_FILE)

    request_id = f"REQ{str(len(df)+1).zfill(3)}"

    new_row = {
        "request_id": request_id,
        "employee_id": request.employee_id,
        "from_date": request.from_date,
        "to_date": request.to_date,
        "reason": request.reason,
        "status": "pending"
    }

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)

    df.to_csv(LEAVE_FILE, index=False)

    return {
        "message": "Leave request submitted",
        "request_id": request_id
    }


# =========================
# Get all leave requests
# =========================

@router.get("/")
def get_all_requests():

    if not os.path.exists(LEAVE_FILE):
        return []

    df = pd.read_csv(LEAVE_FILE)

    return df.to_dict(orient="records")


# =========================
# Get pending requests
# =========================

@router.get("/pending")
def get_pending_requests():

    if not os.path.exists(LEAVE_FILE):
        return []

    df = pd.read_csv(LEAVE_FILE)

    pending = df[df["status"] == "pending"]

    return pending.to_dict(orient="records")


# =========================
# Approve / Reject leave
# =========================

@router.put("/{request_id}")
def update_leave_status(request_id: str, action: LeaveAction):

    if action.status not in ["approved", "rejected"]:
        raise HTTPException(
            status_code=400,
            detail="Status must be approved or rejected"
        )

    if not os.path.exists(LEAVE_FILE):
        raise HTTPException(status_code=404, detail="Leave file not found")

    df = pd.read_csv(LEAVE_FILE)

    if request_id not in df["request_id"].values:
        raise HTTPException(status_code=404, detail="Request not found")

    df.loc[df["request_id"] == request_id, "status"] = action.status

    df.to_csv(LEAVE_FILE, index=False)

    return {
        "message": f"Leave {action.status}"
    }
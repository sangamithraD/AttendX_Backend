from fastapi import APIRouter, UploadFile, File
import face_recognition
import pickle
import os
import csv
from datetime import datetime

router = APIRouter(
    prefix="/face",
    tags=["Face Recognition"]
)

EMBEDDINGS_DIR = "embeddings"
ATTENDANCE_FILE = "data/attendance.csv"


@router.post("/recognize")
async def recognize_face(file: UploadFile = File(...)):

    # Save uploaded image temporarily
    contents = await file.read()

    temp_path = "temp.jpg"

    with open(temp_path, "wb") as f:
        f.write(contents)

    # Load uploaded image
    unknown_image = face_recognition.load_image_file(temp_path)

    # Get face encodings
    unknown_encodings = face_recognition.face_encodings(unknown_image)

    # No face detected
    if len(unknown_encodings) == 0:
        return {
            "matched": False,
            "message": "No face detected"
        }

    unknown_encoding = unknown_encodings[0]

    # Compare with saved embeddings
    for embedding_file in os.listdir(EMBEDDINGS_DIR):

        embedding_path = os.path.join(
            EMBEDDINGS_DIR,
            embedding_file
        )

        with open(embedding_path, "rb") as f:
            known_encoding = pickle.load(f)

        matches = face_recognition.compare_faces(
            [known_encoding],
            unknown_encoding
        )

        if matches[0]:

            employee_id = embedding_file.replace(".pkl", "")

            # Current date and time
            today = datetime.now().strftime("%Y-%m-%d")
            time_now = datetime.now().strftime("%H:%M:%S")

            already_marked = False

            # Check duplicate attendance
            if os.path.exists(ATTENDANCE_FILE):

                with open(ATTENDANCE_FILE, "r") as file:

                    reader = csv.reader(file)

                    for row in reader:

                        if len(row) > 1:

                            if (
                                row[0] == employee_id
                                and row[1] == today
                            ):

                                already_marked = True
                                break

            # Save attendance if not marked
            if not already_marked:

                with open(
                    ATTENDANCE_FILE,
                    "a",
                    newline=""
                ) as file:

                    writer = csv.writer(file)

                    writer.writerow([
                        employee_id,
                        today,
                        time_now,
                        "Present"
                    ])

            return {
                "matched": True,
                "employee_id": employee_id,
                "attendance_marked": not already_marked
            }

    # No matching employee
    return {
        "matched": False,
        "message": "No matching employee found"
    }
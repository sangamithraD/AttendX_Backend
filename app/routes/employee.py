from fastapi import APIRouter, UploadFile, File, Form
import csv
import os
import pickle
import face_recognition

router = APIRouter(
    prefix="/employee",
    tags=["Employee"]
)

EMPLOYEE_CSV = "data/employees.csv"
IMAGE_DIR = "employee_images"
EMBEDDING_DIR = "embeddings"


# =========================
# Get/Search Employees
# =========================
@router.get("/")
def get_employees(search: str = ""):

    employees = []

    if os.path.exists(EMPLOYEE_CSV):

        with open(EMPLOYEE_CSV, "r") as file:

            reader = csv.DictReader(file)

            for row in reader:

                # If no search, return all
                if search == "":
                    employees.append(row)

                else:

                    search_text = search.lower()

                    # Search in all fields
                    if (

                        search_text in row["employee_id"].lower()
                        or search_text in row["name"].lower()
                        or search_text in row["email"].lower()
                        or search_text in row["department"].lower()
                        or search_text in row["phone"].lower()

                    ):

                        employees.append(row)

    return employees
    
# =========================
# Add New Employee
# =========================
@router.post("/add")
async def add_employee(

    employee_id: str = Form(...),
    name: str = Form(...),
    email: str = Form(...),
    department: str = Form(...),
    phone: str = Form(...),
    leave_remaining: int = Form(...),
    file: UploadFile = File(...)

):

    # Create folders if not exists
    os.makedirs(IMAGE_DIR, exist_ok=True)
    os.makedirs(EMBEDDING_DIR, exist_ok=True)
    os.makedirs("data", exist_ok=True)

    # Save image
    image_name = f"{employee_id}.jpg"

    image_path = os.path.join(
        IMAGE_DIR,
        image_name
    )

    contents = await file.read()

    with open(image_path, "wb") as f:
        f.write(contents)

    # Generate face embedding
    image = face_recognition.load_image_file(image_path)

    encodings = face_recognition.face_encodings(image)

    if len(encodings) == 0:

        return {
            "success": False,
            "message": "No face detected in image"
        }

    embedding = encodings[0]

    embedding_path = os.path.join(
        EMBEDDING_DIR,
        f"{employee_id}.pkl"
    )

    with open(embedding_path, "wb") as f:
        pickle.dump(embedding, f)

    # Check if CSV exists
    file_exists = os.path.exists(EMPLOYEE_CSV)

    # Save employee details
    with open(
        EMPLOYEE_CSV,
        "a",
        newline=""
    ) as file:

        fieldnames = [
            "employee_id",
            "name",
            "email",
            "department",
            "phone",
            "leave_remaining",
            "image_name"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        # Write header only once
        if not file_exists:
            writer.writeheader()

        writer.writerow({
            "employee_id": employee_id,
            "name": name,
            "email": email,
            "department": department,
            "phone": phone,
            "leave_remaining": leave_remaining,
            "image_name": image_name
        })

    return {
        "success": True,
        "message": "Employee added successfully",
        "employee_id": employee_id
    }
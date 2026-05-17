import face_recognition
import os
import pickle
import pandas as pd

# Paths
EMPLOYEE_CSV = "data/employees.csv"
IMAGE_FOLDER = "employee_images"
EMBEDDINGS_FOLDER = "embeddings"

# Create embeddings folder if not exists
os.makedirs(EMBEDDINGS_FOLDER, exist_ok=True)

# Read employee data
employees = pd.read_csv(EMPLOYEE_CSV)

for _, employee in employees.iterrows():

    employee_id = employee["employee_id"]
    image_name = employee["image_name"]

    image_path = os.path.join(IMAGE_FOLDER, image_name)

    print(f"Processing {employee_id}...")

    try:
        # Load image
        image = face_recognition.load_image_file(image_path)

        # Generate face encodings
        encodings = face_recognition.face_encodings(image)

        if len(encodings) == 0:
            print(f"No face found in {image_name}")
            continue

        embedding = encodings[0]

        # Save embedding
        embedding_path = os.path.join(
            EMBEDDINGS_FOLDER,
            f"{employee_id}.pkl"
        )

        with open(embedding_path, "wb") as file:
            pickle.dump(embedding, file)

        print(f"Saved embedding for {employee_id}")

    except Exception as e:
        print(f"Error processing {image_name}: {e}")

print("All embeddings generated successfully.")
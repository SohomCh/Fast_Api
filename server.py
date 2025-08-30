# Import FastAPI and related tools
from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
import json

from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional


# -------------------------------
# Define Patient Model
# -------------------------------
class Patient(BaseModel):
    """
    Patient model using Pydantic for validation.
    Each patient has basic info like id, name, age, gender, height, and weight.
    """
    id: Annotated[str, Field(..., description="Patient_id")]
    name: Annotated[str, Field(..., description="Patient name")]
    city: Annotated[str, Field(..., description="City name")]
    age: Annotated[int, Field(..., description="Age of the patient", gt=0, lt=120)]
    gender: Annotated[Literal['Male', 'Female', "Others"], Field(..., description="Gender of the patient")]
    heightCm: Annotated[float, Field(..., description="Height in cm", gt=0)]
    weightKg: Annotated[float, Field(..., description="Weight in kg", gt=0)]

    # Automatically compute BMI whenever patient data is created
    @computed_field
    @property
    def bmi(self) -> float:
        height_m = self.heightCm / 100  # convert cm → meters
        bmi = self.weightKg / (height_m ** 2)  # BMI formula
        return round(bmi, 2)

    # Give health verdict based on BMI
    @computed_field
    @property
    def verdict(self) -> str:
        bmi = self.bmi
        if bmi < 18.5:
            return "Underweight"
        elif 18.5 <= bmi < 24.9:
            return "Normal weight"
        elif 25 <= bmi < 29.9:
            return "Overweight"
        else:
            return "Obesity"


# -------------------------------
# Patient Update Model
# -------------------------------
class PatientUpdate(BaseModel):
    """
    This model is used for updating patient data.
    Fields are optional → only provided fields will be updated.
    """
    name: Optional[str] = None
    city: Optional[str] = None
    age: Optional[int] = Field(None, gt=0, lt=120)
    heightCm: Optional[float] = Field(None, gt=0)
    weightKg: Optional[float] = Field(None, gt=0)


# -------------------------------
# File Handling Functions
# -------------------------------
def reload_data():
    """Load patients data from JSON file."""
    with open('myenv/patients.json', 'r') as f:
        return json.load(f)


def save_data(data):
    """Save patients data back into JSON file."""
    with open('myenv/patients.json', 'w') as f:
        json.dump(data, f, indent=4)


# -------------------------------
# Initialize FastAPI App
# -------------------------------
app = FastAPI()


# -------------------------------
# API Routes
# -------------------------------

@app.get("/")
def read_root():
    """Root endpoint → Simple welcome message"""
    return {"message": "Welcome to Patient database"}


@app.get("/about")
def about():
    """Info about the project"""
    return {"message": "Here you will get patient data"}


@app.get("/view")
def view():
    """View all patients data"""
    return reload_data()


@app.get("/view/{patient_id}")
def get_patient(patient_id: str = Path(..., description="The ID of the patient to retrieve")):
    """
    Get details of a specific patient by ID.
    If ID not found → return 404 error.
    """
    data = reload_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found")


@app.get("/sort")
def sort_patients(
    sort_by: str = Query(..., description="Sort by height, weight, or bmi"),
    order: str = Query("asc", description="Sorted in ascending or descending order"),
):
    """
    Sort patients by a field (height, weight, or bmi).
    Default order → ascending.
    """
    valid_fields = ["heightCm", "weightKg", "bmi"]

    # Check if sort field is valid
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort_by field. Must be one of {valid_fields}")

    # Check if order is valid
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid order. Must be 'asc' or 'desc'")

    data = reload_data()

    # Sort dictionary of patients by chosen field
    sorted_data = dict(
        sorted(data.items(), key=lambda item: item[1][sort_by], reverse=(order == "desc"))
    )
    return sorted_data


@app.post("/create")
def create_patient(patient: Patient):
    """
    Create a new patient.
    - Check if ID already exists (return error if yes).
    - Save new patient data in patients.json.
    """
    data = reload_data()

    # Prevent duplicate patients with same ID
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")

    # Convert Pydantic model → dictionary and store
    data[patient.id] = patient.model_dump()
    save_data(data)

    return {"message": "Patient created successfully", "patient": data[patient.id]}


# -------------------------------
# Update Patient
# -------------------------------
@app.put("/update/{patient_id}")
def update_patient(patient_id: str, patient_update: PatientUpdate):
    """
    Update an existing patient.
    - Only provided fields will be updated.
    - If patient not found → return 404.
    """
    data = reload_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Get existing patient data
    existing_patient = data[patient_id]

    # Apply updates (only non-null fields)
    update_data = patient_update.model_dump(exclude_unset=True)
    existing_patient.update(update_data)

    # Save updated patient
    data[patient_id] = existing_patient
    save_data(data)

    return {"message": "Patient updated successfully", "patient": existing_patient}


# -------------------------------
# Delete Patient
# -------------------------------
@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: str):
    """
    Delete a patient by ID.
    - If patient not found → return 404.
    """
    data = reload_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Remove patient from dictionary
    deleted_patient = data.pop(patient_id)
    save_data(data)

    return {"message": "Patient deleted successfully", "patient": deleted_patient}

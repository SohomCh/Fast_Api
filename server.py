from fastapi import FastAPI,Path,HTTPException,Query
import json

def relod():
    with open('myenv/patients.json', 'r') as f:
        data = json.load(f)
    return data

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Welcome to Patient database"}

@app.get("/about")
def about():
    return {"message": "Here you will get patient data"}


@app.get("/view")
def view():
    data=relod()
    return data
http://127.0.0.1:8000/sort?sort_by=heightCm&order=asc
@app.get("/view/{patient_id}")
def get_patient(patient_id: str=Path(...,description="The ID of the patient to retrieve")):
    data = relod()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404,detail="Patient not found")



@app.get("/sort")
def sort_patients(sort_by= Query(...,description="Sort height wieght bmi"), order:str=Query("asc",description="Sorted in ascending oder")):
    valid_fields = ["heightCm", "weightKg", "bmi"]
    
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400,detail=f"Invalid sort_by field. Must be one of {valid_fields}")
    
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400,detail="Invalid order. Must be 'asc' or 'desc'")

    data=relod()
    sorted_data = dict(sorted(data.items(), key=lambda item: item[1][sort_by], reverse=(order=="desc")))
    return sorted_data


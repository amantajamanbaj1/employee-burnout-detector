from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(title="Employee Burnout Detector")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
employees = []

class EmployeeInput(BaseModel):
    name: str
    work_hours: int
    tasks: int
    meetings: int
    no_rest_day: bool


def calculate_score(data):
    score = 0

    if data.work_hours > 8:
        score += (data.work_hours - 8) * 8

    if data.tasks > 5:
        score += (data.tasks - 5) * 7

    if data.meetings > 4:
        score += (data.meetings - 4) * 6

    if data.no_rest_day:
        score += 25

    score = min(score, 100)

    if score < 35:
        status = "Low Risk"
    elif score < 70:
        status = "Medium Risk"
    else:
        status = "High Risk"

    return score, status


@app.get("/")
def home():
    return {"message": "Burnout Detector API Working"}


@app.post("/employees")
def add_employee(data: EmployeeInput):

    score, status = calculate_score(data)

    employee = {
        "id": len(employees) + 1,
        "name": data.name,
        "burnout_score": score,
        "risk_status": status
    }

    employees.append(employee)

    return employee


@app.get("/employees")
def get_employees():
    return employees

@app.get("/dashboard")
def dashboard():
    total = len(employees)
    high_risk = len([e for e in employees if e["risk_status"] == "High Risk"])
    medium_risk = len([e for e in employees if e["risk_status"] == "Medium Risk"])
    low_risk = len([e for e in employees if e["risk_status"] == "Low Risk"])

    average_score = round(
        sum(e["burnout_score"] for e in employees) / total, 2
    ) if total > 0 else 0

    return {
        "total_employees": total,
        "high_risk": high_risk,
        "medium_risk": medium_risk,
        "low_risk": low_risk,
        "average_score": average_score
    }
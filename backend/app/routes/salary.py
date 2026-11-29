from fastapi import APIRouter, HTTPException

from app.schemas.student import StudentInput
from app.schemas.salary import SalaryResponse
from app.services.salary_service import estimate_salary


router = APIRouter(
    prefix="/api",
    tags=["Salary Regression"],
)


@router.post(
    "/predict-salary",
    response_model=SalaryResponse,
)
def predict_salary(student: StudentInput):
    """
    Optional salary regression endpoint.
    Estimates expected package in LPA based on
    the student's profile attributes.
    """
    try:
        return estimate_salary(student.model_dump())
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Salary estimation failed: {str(e)}",
        )

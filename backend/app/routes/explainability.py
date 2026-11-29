from fastapi import APIRouter, HTTPException

from app.schemas.student import StudentInput
from app.schemas.explainability import (
    ExplainResponse,
    ModelInfoResponse,
)
from app.services.explainability_service import (
    explain_prediction,
    get_model_info,
)


router = APIRouter(
    prefix="/api",
    tags=["Explainability"],
)


@router.get(
    "/model-info",
    response_model=ModelInfoResponse,
)
def model_info():
    """
    Return metadata and global feature importance
    for the deployed placement model.
    """
    try:
        return get_model_info()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load model info: {str(e)}",
        )


@router.post(
    "/explain",
    response_model=ExplainResponse,
)
def explain(student: StudentInput):
    """
    Per-prediction explanation: shows which features
    contributed most to this individual prediction.
    """
    try:
        return explain_prediction(student.model_dump())
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Explanation failed: {str(e)}",
        )

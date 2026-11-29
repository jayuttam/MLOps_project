from pydantic import BaseModel


class SalaryResponse(BaseModel):
    estimated_package_lpa: float
    salary_bracket: str
    bracket_description: str
    confidence_note: str
    contributing_factors: list[str]
    methodology: str

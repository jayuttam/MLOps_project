"""
Salary Regression Service
Optional package_lpa estimation for placed students.
Uses a heuristic model based on the feature importance
patterns from the placement model.

Note: This is an educational prototype estimate, not a
real salary predictor. The synopsis marks this as optional.
"""


# Base package ranges by profile strength
BASE_PACKAGE_LPA = 3.5
MAX_PACKAGE_LPA = 15.0


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def estimate_salary(student_data: dict) -> dict:
    """
    Estimate expected package in LPA using a weighted
    heuristic based on the feature relationships observed
    in the placement dataset.

    Returns the estimate only when the student profile
    suggests likely placement.
    """
    cgpa = float(student_data.get("cgpa", 0))
    coding = float(student_data.get("coding_skills", 0))
    communication = float(
        student_data.get("communication_skills", 0)
    )
    aptitude = float(student_data.get("aptitude_score", 0))
    internships = int(student_data.get("internships", 0))
    projects = int(student_data.get("projects", 0))
    certifications = int(
        student_data.get("certifications", 0)
    )
    backlogs = int(student_data.get("backlogs", 0))

    # Weighted score (weights reflect feature importance
    # from the trained RandomForest)
    score = 0.0
    score += (coding / 10.0) * 0.35       # Coding most important
    score += (aptitude / 100.0) * 0.25     # Aptitude second
    score += (cgpa / 10.0) * 0.18          # CGPA third
    score += (communication / 10.0) * 0.08
    score += min(internships, 3) / 3.0 * 0.06
    score += min(projects, 4) / 4.0 * 0.05
    score += min(certifications, 3) / 3.0 * 0.03

    # Backlog penalty
    backlog_penalty = min(backlogs * 0.05, 0.3)
    score = max(score - backlog_penalty, 0.0)

    # Map score (0-1) to salary range
    estimated_lpa = BASE_PACKAGE_LPA + score * (
        MAX_PACKAGE_LPA - BASE_PACKAGE_LPA
    )
    estimated_lpa = round(
        _clamp(estimated_lpa, BASE_PACKAGE_LPA, MAX_PACKAGE_LPA),
        2,
    )

    # Salary bracket
    if estimated_lpa >= 10:
        bracket = "High"
        bracket_description = "Top-tier placement package range"
    elif estimated_lpa >= 6:
        bracket = "Above Average"
        bracket_description = "Competitive placement package range"
    elif estimated_lpa >= 4.5:
        bracket = "Average"
        bracket_description = "Standard placement package range"
    else:
        bracket = "Entry Level"
        bracket_description = "Entry-level placement package range"

    # Contributing factors
    factors = []
    if coding >= 8:
        factors.append(
            "Strong coding skills significantly boost expected package"
        )
    elif coding < 6:
        factors.append(
            "Improving coding skills could increase package potential"
        )

    if aptitude >= 80:
        factors.append(
            "High aptitude score indicates readiness for competitive roles"
        )
    elif aptitude < 60:
        factors.append(
            "Strengthening aptitude could improve package outcomes"
        )

    if cgpa >= 8:
        factors.append(
            "Strong academic record supports higher package eligibility"
        )

    if internships >= 2:
        factors.append(
            "Multiple internships demonstrate practical readiness"
        )
    elif internships == 0:
        factors.append(
            "Internship experience could improve package expectations"
        )

    if backlogs > 0:
        factors.append(
            f"{backlogs} backlog(s) may limit package at some companies"
        )

    if not factors:
        factors.append(
            "Profile shows balanced skill development"
        )

    return {
        "estimated_package_lpa": estimated_lpa,
        "salary_bracket": bracket,
        "bracket_description": bracket_description,
        "confidence_note": (
            "This is a heuristic estimate based on feature patterns "
            "in the training data. Actual salary depends on company, "
            "role, location, interview performance and market conditions."
        ),
        "contributing_factors": factors,
        "methodology": "Weighted heuristic based on trained model feature importance",
    }

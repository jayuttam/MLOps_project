from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

SAMPLE_STUDENT = {
    "age": 22,
    "degree": "BTech",
    "branch": "CS",
    "cgpa": 8.5,
    "backlogs": 0,
    "internships": 2,
    "certifications": 3,
    "coding_skills": 8.5,
    "communication_skills": 8.0,
    "aptitude_score": 85.0,
    "projects": 3,
}


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_predict_valid():
    res = client.post("/api/predict", json=SAMPLE_STUDENT)
    assert res.status_code == 200
    data = res.json()
    assert data["prediction"] in (0, 1)
    assert 0 <= data["placement_probability"] <= 100
    assert data["status"] in ("Likely Placed", "Needs Improvement")


def test_predict_invalid_range():
    invalid = {**SAMPLE_STUDENT, "cgpa": 12.5}
    res = client.post("/api/predict", json=invalid)
    assert res.status_code == 422


def test_predict_missing_field():
    incomplete = {k: v for k, v in SAMPLE_STUDENT.items() if k != "cgpa"}
    res = client.post("/api/predict", json=incomplete)
    assert res.status_code == 422


def test_recommendations():
    res = client.post("/api/recommendations", json=SAMPLE_STUDENT)
    assert res.status_code == 200
    data = res.json()
    assert "skill_gaps" in data and len(data["skill_gaps"]) > 0
    assert "career_roles" in data and len(data["career_roles"]) > 0
    assert "learning_recommendations" in data and len(data["learning_recommendations"]) > 0


def test_explain():
    res = client.post("/api/explain", json=SAMPLE_STUDENT)
    assert res.status_code == 200
    data = res.json()
    assert data["prediction"] in (0, 1)
    assert len(data["feature_contributions"]) > 0
    assert "explanation_method" in data


def test_model_info():
    res = client.get("/api/model-info")
    assert res.status_code == 200
    data = res.json()
    assert data["model_type"] == "RandomForestClassifier"
    assert data["n_features"] > 0
    assert len(data["feature_importance"]) > 0


def test_predict_salary():
    res = client.post("/api/predict-salary", json=SAMPLE_STUDENT)
    assert res.status_code == 200
    data = res.json()
    assert 3.5 <= data["estimated_package_lpa"] <= 15.0
    assert data["salary_bracket"] in ("High", "Above Average", "Average", "Entry Level")


def test_metrics():
    client.get("/health")
    res = client.get("/metrics")
    assert res.status_code == 200
    assert "text/plain" in res.headers["content-type"]
    assert "careerai_request_count" in res.text
    assert "careerai_request_latency_seconds" in res.text
    assert "careerai_error_count" in res.text

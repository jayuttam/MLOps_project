from pydantic import BaseModel


class FeatureContribution(BaseModel):
    feature: str
    importance: float
    value: float
    contribution: float
    direction: str


class ExplainResponse(BaseModel):
    prediction: int
    probability: float
    status: str
    feature_contributions: list[FeatureContribution]
    top_positive_factors: list[FeatureContribution]
    top_negative_factors: list[FeatureContribution]
    explanation_method: str


class FeatureImportance(BaseModel):
    feature: str
    importance: float


class ModelInfoResponse(BaseModel):
    model_type: str
    n_estimators: int | None
    max_depth: int | None
    n_features: int
    classes: list[int]
    input_features: list[str]
    preprocessing: dict[str, str]
    feature_importance: list[FeatureImportance]

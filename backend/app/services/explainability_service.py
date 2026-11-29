"""
Explainability Service
Provides global feature importance and per-prediction explanations
using the trained RandomForest pipeline.
"""

import os
import numpy as np
import pandas as pd
import joblib
from sklearn.inspection import permutation_importance


MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "ml",
    "final_placement_model.joblib",
)

pipeline = joblib.load(MODEL_PATH)

# Extract components
preprocessor = pipeline.named_steps["preprocessor"]
classifier = pipeline.named_steps["model"]


# Readable feature name mapping
FEATURE_DISPLAY_NAMES = {
    "num__age": "Age",
    "num__cgpa": "CGPA",
    "num__backlogs": "Backlogs",
    "num__internships": "Internships",
    "num__certifications": "Certifications",
    "num__coding_skills": "Coding Skills",
    "num__communication_skills": "Communication Skills",
    "num__aptitude_score": "Aptitude Score",
    "num__projects": "Projects",
    "cat__degree_BCA": "Degree: BCA",
    "cat__degree_BE": "Degree: BE",
    "cat__degree_BSc": "Degree: BSc",
    "cat__degree_BTech": "Degree: B.Tech",
    "cat__branch_AI": "Branch: AI",
    "cat__branch_CS": "Branch: CS",
    "cat__branch_DS": "Branch: DS",
    "cat__branch_Electrical": "Branch: Electrical",
    "cat__branch_IT": "Branch: IT",
    "cat__branch_Mechanical": "Branch: Mechanical",
}

RAW_FEATURE_NAMES = list(preprocessor.get_feature_names_out())


def _readable(name: str) -> str:
    return FEATURE_DISPLAY_NAMES.get(name, name)


def get_global_feature_importance() -> list[dict]:
    """
    Return global feature importances from the RandomForest.
    Sorted from most to least important.
    """
    importances = classifier.feature_importances_
    names = RAW_FEATURE_NAMES

    items = [
        {
            "feature": _readable(names[i]),
            "importance": round(float(importances[i]), 5),
        }
        for i in range(len(names))
    ]

    items.sort(key=lambda x: x["importance"], reverse=True)
    return items


def get_model_info() -> dict:
    """
    Return metadata about the deployed model.
    """
    return {
        "model_type": type(classifier).__name__,
        "n_estimators": getattr(classifier, "n_estimators", None),
        "max_depth": getattr(classifier, "max_depth", None),
        "n_features": len(RAW_FEATURE_NAMES),
        "classes": [int(c) for c in classifier.classes_],
        "input_features": list(
            preprocessor.feature_names_in_
        ),
        "preprocessing": {
            "numeric": "StandardScaler",
            "categorical": "OneHotEncoder",
        },
        "feature_importance": get_global_feature_importance(),
    }


def explain_prediction(student_data: dict) -> dict:
    """
    Per-prediction explanation using tree-based feature contributions.
    Uses the mean decrease in impurity to weight each feature,
    combined with the student's actual transformed values.
    """
    input_df = pd.DataFrame([student_data])

    # Get prediction
    prediction = int(pipeline.predict(input_df)[0])
    probabilities = pipeline.predict_proba(input_df)[0]
    probability = round(float(probabilities[1]) * 100, 2)

    # Transform input through preprocessor
    transformed = preprocessor.transform(input_df)
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()
    transformed = transformed[0]

    # Feature contributions = importance * |transformed value|
    importances = classifier.feature_importances_
    names = RAW_FEATURE_NAMES

    contributions = []
    for i in range(len(names)):
        raw_name = names[i]
        readable = _readable(raw_name)
        imp = float(importances[i])
        val = float(transformed[i])

        # Contribution magnitude
        contribution = round(imp * abs(val), 5)

        # Direction: positive = helps placement, negative = hurts
        direction = "positive" if val > 0 else "negative"
        if "backlogs" in raw_name.lower():
            direction = "negative" if val > 0 else "positive"

        contributions.append(
            {
                "feature": readable,
                "importance": round(imp, 5),
                "value": round(val, 4),
                "contribution": contribution,
                "direction": direction,
            }
        )

    contributions.sort(
        key=lambda x: x["contribution"], reverse=True
    )

    # Top factors
    top_positive = [
        c for c in contributions if c["direction"] == "positive"
    ][:5]
    top_negative = [
        c for c in contributions if c["direction"] == "negative"
    ][:3]

    return {
        "prediction": prediction,
        "probability": probability,
        "status": (
            "Likely Placed"
            if prediction == 1
            else "Needs Improvement"
        ),
        "feature_contributions": contributions,
        "top_positive_factors": top_positive,
        "top_negative_factors": top_negative,
        "explanation_method": "Tree-based feature importance × transformed value",
    }

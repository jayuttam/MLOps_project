
import axios from "axios";
import type {
  StudentInput,
  PredictionResponse,
} from "../types/student";

// Use relative API URL so requests go to the same EC2 server
const api = axios.create({
  baseURL: "/api",
  headers: {
    "Content-Type": "application/json",
  },
});

// ================================
// Placement Prediction API
// ================================

export const predictPlacement = async (
  student: StudentInput
): Promise<PredictionResponse> => {
  const response = await api.post<PredictionResponse>(
    "/predict",
    student
  );

  return response.data;
};

// ================================
// Recommendation API
// ================================

export interface SkillGap {
  skill: string;
  current: number;
  required: number;
  gap: number;
  recommendation: string;
}

export interface RecommendationResponse {
  skill_gaps: SkillGap[];
  career_roles: string[];
  learning_recommendations: string[];
}

export const getRecommendations = async (
  student: StudentInput
): Promise<RecommendationResponse> => {
  const response = await api.post<RecommendationResponse>(
    "/recommendations",
    student
  );

  return response.data;
};

// ================================
// Explainability API
// ================================

export interface FeatureContribution {
  feature: string;
  importance: number;
  value: number;
  contribution: number;
  direction: string;
}

export interface ExplainResponse {
  prediction: number;
  probability: number;
  status: string;
  feature_contributions: FeatureContribution[];
  top_positive_factors: FeatureContribution[];
  top_negative_factors: FeatureContribution[];
  explanation_method: string;
}

export const explainPrediction = async (
  student: StudentInput
): Promise<ExplainResponse> => {
  const response = await api.post<ExplainResponse>(
    "/explain",
    student
  );

  return response.data;
};

// ================================
// Model Info API
// ================================

export interface FeatureImportance {
  feature: string;
  importance: number;
}

export interface ModelInfoResponse {
  model_type: string;
  n_estimators: number | null;
  max_depth: number | null;
  n_features: number;
  classes: number[];
  input_features: string[];
  preprocessing: Record<string, string>;
  feature_importance: FeatureImportance[];
}

export const getModelInfo = async (): Promise<ModelInfoResponse> => {
  const response = await api.get<ModelInfoResponse>(
    "/model-info"
  );

  return response.data;
};

// ================================
// Salary Regression API
// ================================

export interface SalaryResponse {
  estimated_package_lpa: number;
  salary_bracket: string;
  bracket_description: string;
  confidence_note: string;
  contributing_factors: string[];
  methodology: string;
}

export const predictSalary = async (
  student: StudentInput
): Promise<SalaryResponse> => {
  const response = await api.post<SalaryResponse>(
    "/predict-salary",
    student
  );

  return response.data;
};

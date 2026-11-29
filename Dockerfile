# =========================================
# CareerAI Dockerfile
# Multi-stage build: React frontend + FastAPI backend
# =========================================

# ---------- Stage 1: Build React frontend ----------
FROM node:20-alpine AS frontend-build

WORKDIR /build

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY frontend/ ./
RUN npm run build


# ---------- Stage 2: Python application ----------
FROM python:3.13-slim AS runtime

LABEL maintainer="Jay Uttam"
LABEL description="CareerAI – MLOps Student Placement Prediction"

# Prevent Python from writing .pyc and enable unbuffered logs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install Python dependencies
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source
COPY backend/app ./app
COPY backend/ml ./ml

# Copy frontend build output
COPY --from=frontend-build /build/dist ./frontend/dist

# Expose the API port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

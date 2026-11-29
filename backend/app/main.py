import time
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

from app.routes.prediction import router as prediction_router
from app.routes.recommendation import router as recommendation_router
from app.routes.explainability import router as explainability_router
from app.routes.salary import router as salary_router


app = FastAPI(
    title="CareerAI API",
    description="AI-powered Student Placement Prediction API",
    version="1.0.0",
)


# ================================
# CORS
# ================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ================================
# Prometheus Metrics (manual)
# ================================

REQUEST_COUNT: dict[str, int] = {}
REQUEST_LATENCY: dict[str, list[float]] = {}
ERROR_COUNT: dict[str, int] = {}


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    """Track request count, latency and errors per endpoint."""
    path = request.url.path
    method = request.method
    key = f"{method} {path}"

    start = time.time()

    try:
        response = await call_next(request)
        duration = time.time() - start

        REQUEST_COUNT[key] = REQUEST_COUNT.get(key, 0) + 1

        if key not in REQUEST_LATENCY:
            REQUEST_LATENCY[key] = []
        REQUEST_LATENCY[key].append(duration)
        # Keep only the last 100 entries per endpoint
        if len(REQUEST_LATENCY[key]) > 100:
            REQUEST_LATENCY[key] = REQUEST_LATENCY[key][-100:]

        if response.status_code >= 400:
            ERROR_COUNT[key] = ERROR_COUNT.get(key, 0) + 1

        return response

    except Exception:
        duration = time.time() - start
        ERROR_COUNT[key] = ERROR_COUNT.get(key, 0) + 1
        raise


# ================================
# API routes
# ================================

app.include_router(prediction_router)
app.include_router(recommendation_router)
app.include_router(explainability_router)
app.include_router(salary_router)


# ================================
# Health check
# ================================

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "version": "1.0.0",
    }


# ================================
# Prometheus-compatible /metrics
# ================================

@app.get("/metrics")
def metrics():
    """
    Expose application metrics in Prometheus text format.
    Tracks request_count, request_latency_seconds and
    error_count per endpoint.
    """
    lines = []
    lines.append("# HELP careerai_request_count Total request count per endpoint")
    lines.append("# TYPE careerai_request_count counter")
    for key, count in sorted(REQUEST_COUNT.items()):
        method, path = key.split(" ", 1)
        lines.append(
            f'careerai_request_count{{method="{method}",path="{path}"}} {count}'
        )

    lines.append("")
    lines.append("# HELP careerai_request_latency_seconds Average request latency")
    lines.append("# TYPE careerai_request_latency_seconds gauge")
    for key, durations in sorted(REQUEST_LATENCY.items()):
        method, path = key.split(" ", 1)
        avg = sum(durations) / len(durations) if durations else 0
        lines.append(
            f'careerai_request_latency_seconds{{method="{method}",path="{path}"}} {avg:.6f}'
        )

    lines.append("")
    lines.append("# HELP careerai_error_count Total error count per endpoint")
    lines.append("# TYPE careerai_error_count counter")
    for key, count in sorted(ERROR_COUNT.items()):
        method, path = key.split(" ", 1)
        lines.append(
            f'careerai_error_count{{method="{method}",path="{path}"}} {count}'
        )

    lines.append("")
    return PlainTextResponse(
        content="\n".join(lines),
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )


# ================================
# React frontend
# ================================

FRONTEND_DIR = Path("/app/frontend/dist")


# Serve React assets
if FRONTEND_DIR.exists():

    assets_dir = FRONTEND_DIR / "assets"

    if assets_dir.exists():
        app.mount(
            "/assets",
            StaticFiles(directory=assets_dir),
            name="assets",
        )


# React home page
@app.get("/")
async def serve_home():
    return FileResponse(
        FRONTEND_DIR / "index.html"
    )


# React Router support
@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):

    requested_file = FRONTEND_DIR / full_path

    if requested_file.is_file():
        return FileResponse(requested_file)

    return FileResponse(
        FRONTEND_DIR / "index.html"
    )

"""ResumeAlign backend — FastAPI entrypoint.

Run locally:  uvicorn app.main:app --reload --port 8000
Docs:          http://localhost:8000/docs
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import get_settings
from .routes import resume as resume_routes
from .services.gemini import check_configured_model

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("resumealign")

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Warn at startup if the configured Gemini model is not available
    # for this key (e.g. a retired model) — never block startup.
    if settings.gemini_api_key:
        check_configured_model()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="ResumeAlign API",
    description=(
        "AI resume customizer. Resume text is sent to the configured "
        "Gemini model for customization; uploads are processed in memory "
        "and never stored."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception):
    # Never leak stack traces or resume content to the client.
    logger.exception("Unhandled error on %s", request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error.", "code": "internal"})


@app.get("/health")
def health():
    return {"status": "ok", "service": "resumealign", "gemini_configured": bool(settings.gemini_api_key)}


app.include_router(resume_routes.router)

"""Resume API routes. Uploaded files are processed in memory and never stored."""
import logging

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response

from ..config import get_settings
from ..schemas import (
    CoverLetterRequest,
    CoverLetterResponse,
    CustomizeRequest,
    CustomizeResponse,
    ExportRequest,
    ParseResponse,
)
from ..services import exporter, gemini, scoring
from ..services.diff import compute_changes
from ..services.parser import extract_text, split_sections

logger = logging.getLogger("resumealign.routes")
router = APIRouter(prefix="/api/resume", tags=["resume"])


@router.post("/parse", response_model=ParseResponse)
async def parse_resume(file: UploadFile = File(...)):
    settings = get_settings()
    data = await file.read()
    # FastAPI already caps by our check; read() on a 5 MB file is safe.
    try:
        text = extract_text(data, file.filename or "", settings.max_upload_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    logger.info("Parsed resume: %s chars=%d", file.filename, len(text))
    return ParseResponse(
        filename=file.filename or "resume",
        text=text,
        char_count=len(text),
        word_count=len(text.split()),
        sections=split_sections(text),
    )


@router.post("/customize", response_model=CustomizeResponse)
async def customize_resume(payload: CustomizeRequest):
    try:
        customized = gemini.customize_resume_with_gemini(
            payload.resume_text, payload.job_description, [s.value for s in payload.sections]
        )
    except gemini.LLMError as exc:
        raise HTTPException(status_code=exc.status, detail=str(exc)) from exc

    customized_text = exporter.resume_to_text(customized)
    scores = scoring.compute_scores(payload.resume_text, customized_text, payload.job_description)
    changes = compute_changes(payload.resume_text, customized_text)

    logger.info(
        "Customized resume: orig=%.1f customized=%.1f",
        scores["original_score"], scores["customized_score"],
    )
    return CustomizeResponse(customized_resume=customized, changes=changes, **scores)  # type: ignore[arg-type]


@router.post("/export")
async def export_resume(payload: ExportRequest):
    data, media_type, ext = exporter.export_resume(payload.resume, payload.format)
    filename = f"{payload.filename}.{ext}"
    return Response(
        content=data,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/cover-letter", response_model=CoverLetterResponse)
async def cover_letter(payload: CoverLetterRequest):
    try:
        letter = gemini.generate_cover_letter_with_gemini(
            payload.resume_text, payload.job_description, payload.company_name, payload.role_title
        )
    except gemini.LLMError as exc:
        raise HTTPException(status_code=exc.status, detail=str(exc)) from exc
    return CoverLetterResponse(cover_letter=letter)

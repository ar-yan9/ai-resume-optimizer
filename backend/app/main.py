"""FastAPI application for the AI Resume Optimizer.

Two endpoints do the work: one takes an uploaded resume file plus a job
description, the other takes resume text plus a job description. Both run the
same local analysis. No network calls, no models, no keys.
"""

from __future__ import annotations

import os
from typing import List

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from . import __version__
from .analysis import AnalysisResult, analyse
from .extract import MAX_BYTES, ExtractError, extract
from .schemas import (
    AnalysisOut,
    AnalyzeTextIn,
    CheckOut,
    HealthOut,
    KeywordOut,
    PhraseOut,
    ResumeOut,
    ScoreOut,
    SectionOut,
)

MAX_JD_CHARS = 60_000

app = FastAPI(
    title="AI Resume Optimizer API",
    version=__version__,
    description=(
        "Compares a resume with a job description and reports keyword overlap. "
        "The score is a text-overlap figure, not an ATS score."
    ),
)

_default_origins = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"
ALLOWED_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", _default_origins).split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

_ERROR_STATUS = {
    "unsupported": 415,
    "too_large": 413,
    "encrypted": 422,
    "no_text": 422,
    "unreadable": 422,
}


def _build(result: AnalysisResult, file_name: str | None, file_type: str, warnings: List[str]) -> AnalysisOut:
    return AnalysisOut(
        resume=ResumeOut(
            file_name=file_name,
            file_type=file_type,
            characters=result.resume_characters,
            words=result.resume_words,
            emails=result.emails,
            phones=result.phones,
            links=result.links,
            sections=[SectionOut(**s.__dict__) for s in result.sections],
        ),
        score=ScoreOut(
            keyword_overlap=result.keyword_overlap,
            weighted_overlap=result.weighted_overlap,
            matched_keywords=result.matched_keywords,
            total_keywords=result.total_keywords,
            matched_weight=result.matched_weight,
            total_weight=result.total_weight,
        ),
        matched=[KeywordOut(term=t, weight=w) for t, w in result.matched],
        missing=[KeywordOut(term=t, weight=w) for t, w in result.missing],
        phrases=PhraseOut(
            matched=result.matched_phrases,
            missing=result.missing_phrases,
            total=result.total_phrases,
            matched_total=len(result.matched_phrases),
        ),
        checks=[CheckOut(**c.__dict__) for c in result.checks],
        disclaimers=result.disclaimers,
        warnings=warnings,
    )


def _run(resume_text: str, job_description: str, file_name: str | None, file_type: str, warnings: List[str]) -> AnalysisOut:
    if not job_description or not job_description.strip():
        raise HTTPException(status_code=400, detail="Paste the job description before analysing.")
    if len(job_description) > MAX_JD_CHARS:
        raise HTTPException(status_code=400, detail="That job description is too long. Paste up to 60,000 characters.")
    if not resume_text or not resume_text.strip():
        raise HTTPException(status_code=400, detail="The resume has no readable text.")
    try:
        result = analyse(resume_text, job_description)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return _build(result, file_name, file_type, warnings)


@app.get("/api/health", response_model=HealthOut)
def health() -> HealthOut:
    return HealthOut(status="ok", version=__version__, max_upload_mb=MAX_BYTES // (1024 * 1024))


@app.post("/api/analyze", response_model=AnalysisOut)
async def analyze_file(
    resume: UploadFile = File(..., description="PDF, DOCX or TXT resume"),
    job_description: str = Form(...),
) -> AnalysisOut:
    data = await resume.read()
    try:
        extracted = extract(resume.filename or "", data)
    except ExtractError as exc:
        raise HTTPException(
            status_code=_ERROR_STATUS.get(exc.code, 422), detail=str(exc)
        ) from exc
    return _run(
        extracted.text,
        job_description,
        resume.filename,
        extracted.kind,
        extracted.warnings,
    )


@app.post("/api/analyze-text", response_model=AnalysisOut)
def analyze_text(payload: AnalyzeTextIn) -> AnalysisOut:
    return _run(payload.resume_text, payload.job_description, None, "text", [])

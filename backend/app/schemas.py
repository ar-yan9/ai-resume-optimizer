"""Response models for the API."""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class SectionOut(BaseModel):
    name: str
    label: str
    word_count: int
    matched_keywords: int


class KeywordOut(BaseModel):
    term: str
    weight: int


class ScoreOut(BaseModel):
    keyword_overlap: float = Field(description="Percent of distinct job keywords found in the resume.")
    weighted_overlap: float = Field(description="Percent of job keyword weight found in the resume.")
    matched_keywords: int
    total_keywords: int
    matched_weight: int
    total_weight: int


class PhraseOut(BaseModel):
    matched: List[str]
    missing: List[str]
    total: int
    matched_total: int


class ResumeOut(BaseModel):
    file_name: str | None = None
    file_type: str
    characters: int
    words: int
    emails: List[str]
    phones: List[str]
    links: List[str]
    sections: List[SectionOut]


class CheckOut(BaseModel):
    id: str
    label: str
    status: str = Field(description="pass, warn, fail or info")
    detail: str


class AnalysisOut(BaseModel):
    resume: ResumeOut
    score: ScoreOut
    matched: List[KeywordOut]
    missing: List[KeywordOut]
    phrases: PhraseOut
    checks: List[CheckOut]
    disclaimers: List[str]
    warnings: List[str]


class HealthOut(BaseModel):
    status: str
    version: str
    max_upload_mb: int


class AnalyzeTextIn(BaseModel):
    resume_text: str = Field(min_length=1)
    job_description: str = Field(min_length=1)

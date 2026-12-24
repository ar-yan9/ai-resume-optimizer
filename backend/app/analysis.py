"""Resume analysis: section detection, keyword overlap and simple checks.

All of it is deterministic local text processing. The scores are overlap
figures between two documents. They are not an ATS score, they do not rank
candidates and they say nothing about whether anyone gets hired.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Sequence, Tuple

from .text import adjacent_pairs, keyword_set, keyword_weights, tokenize

MAX_LISTED = 40

# (canonical name, display label, accepted heading spellings)
SECTION_HEADINGS: Sequence[Tuple[str, str, Sequence[str]]] = (
    ("summary", "Summary", ("summary", "profile", "about", "about me", "objective", "career objective", "professional summary")),
    ("experience", "Experience", ("experience", "work experience", "professional experience", "employment", "employment history", "internships", "internship experience")),
    ("education", "Education", ("education", "academics", "academic background", "qualifications", "educational qualifications")),
    ("skills", "Skills", ("skills", "technical skills", "core skills", "key skills", "technologies", "tech stack", "core competencies", "competencies")),
    ("projects", "Projects", ("projects", "personal projects", "academic projects", "selected projects", "key projects")),
    ("certifications", "Certifications", ("certifications", "certificates", "licenses", "certifications and courses", "courses")),
    ("achievements", "Achievements", ("achievements", "awards", "honors", "honours", "accomplishments")),
    ("publications", "Publications", ("publications", "research", "research papers", "papers")),
    ("languages", "Languages", ("languages", "languages known")),
)

_HEADING_CLEAN = re.compile(r"^[\s\-\u2022*#>|·]+|[\s:.\-]+$")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.\-]?)?(?:\(?\d{2,5}\)?[\s.\-]?){2,5}\d{2,4}")
_LINK_RE = re.compile(r"(?:https?://|www\.)[^\s,;)]+|\b(?:github\.com|linkedin\.com)/[^\s,;)]+", re.I)
_BULLET_RE = re.compile(r"^\s*(?:[\-\u2022*\u00b7\u25aa>]|\d{1,2}[.)])\s+")
_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")


@dataclass
class Section:
    name: str
    label: str
    word_count: int
    matched_keywords: int = 0


@dataclass
class Check:
    id: str
    label: str
    status: str  # pass | warn | fail | info
    detail: str


@dataclass
class AnalysisResult:
    resume_characters: int
    resume_words: int
    emails: List[str]
    phones: List[str]
    links: List[str]
    sections: List[Section]
    keyword_overlap: float
    weighted_overlap: float
    matched_keywords: int
    total_keywords: int
    matched_weight: int
    total_weight: int
    matched: List[Tuple[str, int]]
    missing: List[Tuple[str, int]]
    matched_phrases: List[str]
    missing_phrases: List[str]
    total_phrases: int
    checks: List[Check]
    disclaimers: List[str] = field(default_factory=list)


def _clean_heading(line: str) -> str:
    text = _HEADING_CLEAN.sub("", line).lower()
    return re.sub(r"\s+", " ", text)


def _heading_for(line: str) -> Tuple[str, str] | None:
    raw = line.strip()
    if not raw or len(raw) > 48:
        return None
    if raw.endswith(".") or "@" in raw:
        return None
    cleaned = _clean_heading(raw)
    if not cleaned or len(cleaned.split()) > 5:
        return None
    for name, label, spellings in SECTION_HEADINGS:
        if cleaned in spellings:
            return name, label
    return None


def detect_sections(text: str) -> Tuple[List[Section], Dict[str, str]]:
    """Split a resume into labelled sections using its own headings.

    Returns the sections and a mapping of section name to its raw text. Text
    before the first recognised heading is returned under the "header" key.
    """
    lines = text.splitlines()
    blocks: List[Tuple[str, str, List[str]]] = [("header", "Header", [])]
    for line in lines:
        heading = _heading_for(line)
        if heading:
            blocks.append((heading[0], heading[1], []))
        else:
            blocks[-1][2].append(line)

    texts: Dict[str, str] = {}
    sections: List[Section] = []
    for name, label, body in blocks:
        joined = "\n".join(body).strip()
        if not joined and name != "header":
            continue
        texts[name] = joined
        if name == "header":
            continue
        sections.append(Section(name=name, label=label, word_count=len(joined.split())))
    return sections, texts


def _unique(values: Sequence[str]) -> List[str]:
    seen = set()
    out = []
    for value in values:
        key = value.lower()
        if key not in seen:
            seen.add(key)
            out.append(value)
    return out


def _contact(text: str) -> Tuple[List[str], List[str], List[str]]:
    emails = _unique(_EMAIL_RE.findall(text))
    links = _unique(m.group(0).rstrip(".") for m in _LINK_RE.finditer(text))
    phones: List[str] = []
    for match in _PHONE_RE.finditer(text):
        candidate = match.group(0).strip()
        digits = re.sub(r"\D", "", candidate)
        if 10 <= len(digits) <= 13 and not candidate.startswith("20"):
            phones.append(candidate)
    return emails, _unique(phones)[:3], links


def _checks(
    text: str,
    emails: List[str],
    phones: List[str],
    links: List[str],
    sections: List[Section],
    words: int,
    weighted_overlap: float,
    bullets: int,
    years: int,
) -> List[Check]:
    checks: List[Check] = []

    checks.append(
        Check(
            "email",
            "Email address is on the resume",
            "pass" if emails else "fail",
            emails[0] if emails else "No email address was found in the extracted text.",
        )
    )
    checks.append(
        Check(
            "phone",
            "Phone number is on the resume",
            "pass" if phones else "warn",
            phones[0] if phones else "No phone number was found. Add one if you want to be called.",
        )
    )
    has_code_link = any(("github" in link.lower() or "linkedin" in link.lower()) for link in links)
    checks.append(
        Check(
            "links",
            "GitHub or LinkedIn link",
            "pass" if has_code_link else "warn",
            next((l for l in links if "github" in l.lower() or "linkedin" in l.lower()), "")
            or "No GitHub or LinkedIn link found. Recruiters often look for one.",
        )
    )

    if words < 150:
        status, detail = "warn", f"Only {words} words of text. That is very short for a resume."
    elif words < 250:
        status, detail = "warn", f"{words} words. Short for a resume; check nothing is missing."
    elif words <= 1100:
        status, detail = "pass", f"{words} words, a normal length for a one or two page resume."
    else:
        status, detail = "warn", f"{words} words. Long for a resume; consider cutting to the relevant parts."
    checks.append(Check("length", "Resume length", status, detail))

    present = {s.name for s in sections}
    core = [("experience", "Experience"), ("skills", "Skills"), ("education", "Education")]
    missing_core = [label for name, label in core if name not in present]
    checks.append(
        Check(
            "sections",
            "Core sections found",
            "pass" if not missing_core else "warn",
            "Experience, Skills and Education were all recognised as headings."
            if not missing_core
            else "No heading recognised for: " + ", ".join(missing_core) + ". Plain headings help both people and software.",
        )
    )

    checks.append(
        Check(
            "bullets",
            "Bullet points",
            "pass" if bullets >= 6 else "warn",
            f"{bullets} bullet line(s) found."
            if bullets
            else "No bullet lines found. Bullets make achievements easier to scan.",
        )
    )

    checks.append(
        Check(
            "dates",
            "Dates on the resume",
            "pass" if years >= 2 else "warn",
            f"{years} year reference(s) found."
            if years
            else "No years found. Add dates to your experience and education entries.",
        )
    )

    if weighted_overlap >= 55:
        status, detail = "pass", "The job description's main repeated words appear in the resume."
    elif weighted_overlap >= 35:
        status, detail = "warn", "Some job description keywords are missing. Look at the missing list below."
    else:
        status, detail = "warn", "Most of the job description's keywords are missing from this resume."
    checks.append(Check("coverage", "Keyword coverage", status, detail))

    return checks


def analyse(resume_text: str, job_description: str) -> AnalysisResult:
    """Compare a resume against a job description."""
    resume_text = resume_text or ""
    job_description = job_description or ""

    weights = keyword_weights(job_description)
    if not weights:
        raise ValueError("The job description has no usable keywords. Paste the full description.")

    resume_tokens = tokenize(resume_text)
    resume_keywords = set(resume_tokens)

    matched_weights = {term: w for term, w in weights.items() if term in resume_keywords}
    total_weight = sum(weights.values())
    matched_weight = sum(matched_weights.values())
    keyword_overlap = round(100.0 * len(matched_weights) / len(weights), 1)
    weighted_overlap = round(100.0 * matched_weight / total_weight, 1)

    matched_sorted = sorted(matched_weights.items(), key=lambda kv: (-kv[1], kv[0]))
    missing_sorted = sorted(
        ((term, w) for term, w in weights.items() if term not in resume_keywords),
        key=lambda kv: (-kv[1], kv[0]),
    )

    jd_pairs = list(dict.fromkeys(adjacent_pairs(tokenize(job_description))))
    resume_pair_set = set(adjacent_pairs(resume_tokens))
    matched_phrases = [p for p in jd_pairs if p in resume_pair_set]
    missing_phrases = [p for p in jd_pairs if p not in resume_pair_set]

    sections, section_texts = detect_sections(resume_text)
    for section in sections:
        section_keywords = keyword_set(section_texts.get(section.name, ""))
        section.matched_keywords = len(section_keywords & set(weights))

    emails, phones, links = _contact(resume_text)
    words = len(resume_text.split())
    bullets = sum(1 for line in resume_text.splitlines() if _BULLET_RE.match(line))
    years = len(_YEAR_RE.findall(resume_text))

    checks = _checks(
        resume_text, emails, phones, links, sections, words, weighted_overlap, bullets, years
    )

    disclaimers = [
        "This score is keyword overlap between your resume and this job description. "
        "It is not a real ATS score and it does not predict hiring outcomes.",
        "Matching is literal words and adjacent two-word phrases, after lowercasing and a short "
        "fixed list of spelling variants. It does not understand meaning or synonyms.",
        "Repetition in a job description raises a word's weight. That is a crude stand-in for "
        "importance, not evidence that the skill is required.",
    ]

    return AnalysisResult(
        resume_characters=len(resume_text),
        resume_words=words,
        emails=emails,
        phones=phones,
        links=links,
        sections=sections,
        keyword_overlap=keyword_overlap,
        weighted_overlap=weighted_overlap,
        matched_keywords=len(matched_weights),
        total_keywords=len(weights),
        matched_weight=matched_weight,
        total_weight=total_weight,
        matched=matched_sorted[:MAX_LISTED],
        missing=missing_sorted[:MAX_LISTED],
        matched_phrases=matched_phrases[:MAX_LISTED],
        missing_phrases=missing_phrases[:MAX_LISTED],
        total_phrases=len(jd_pairs),
        checks=checks,
        disclaimers=disclaimers,
    )

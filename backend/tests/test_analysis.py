import pytest

from app.analysis import analyse, detect_sections
from tests.fixtures import SAMPLE_JD, SAMPLE_RESUME


def test_sections_are_detected_from_headings():
    sections, texts = detect_sections(SAMPLE_RESUME)
    names = [s.name for s in sections]
    assert names[:4] == ["summary", "experience", "projects", "skills"]
    assert "education" in names
    assert "Backend Intern" in texts["experience"]


def test_overlap_math_on_a_controlled_pair():
    result = analyse("I know python", "python python react")
    # Distinct keywords: python, react -> 1 of 2.
    assert result.keyword_overlap == 50.0
    # Weight: 3 total, python carries 2 -> 66.7.
    assert result.weighted_overlap == 66.7
    assert result.total_weight == 3
    assert result.matched_weight == 2
    assert [term for term, _ in result.missing] == ["react"]


def test_sample_resume_against_sample_job_description():
    result = analyse(SAMPLE_RESUME, SAMPLE_JD)
    matched_terms = {term for term, _ in result.matched}
    assert {"python", "fastapi", "postgresql", "docker", "pytest"} <= matched_terms
    assert result.keyword_overlap > 50
    assert result.sections
    assert any(section.matched_keywords for section in result.sections)


def test_phrases_need_adjacent_words_in_the_same_order():
    same = analyse("built with machine learning here", "machine learning engineer")
    assert "machine learning" in same.matched_phrases

    reversed_order = analyse("learning machine", "machine learning engineer")
    assert "machine learning" in reversed_order.missing_phrases


def test_checks_flag_a_resume_without_contact_details():
    result = analyse("Skills\nPython, SQL", "python sql")
    by_id = {check.id: check for check in result.checks}
    assert by_id["email"].status == "fail"
    assert by_id["sections"].status == "warn"


def test_disclaimers_say_it_is_not_an_ats_score():
    result = analyse(SAMPLE_RESUME, SAMPLE_JD)
    joined = " ".join(result.disclaimers).lower()
    assert "not a real ats score" in joined
    assert "does not predict hiring outcomes" in joined


def test_job_description_without_keywords_is_rejected():
    with pytest.raises(ValueError):
        analyse(SAMPLE_RESUME, "and the of to")

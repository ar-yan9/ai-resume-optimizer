import pytest

from app.extract import ExtractError, _clean, extract
from tests.fixtures import SAMPLE_RESUME, make_blank_pdf, make_docx, make_pdf


def test_pdf_text_is_extracted():
    result = extract("resume.pdf", make_pdf(["Aryan Giri", "Python and FastAPI developer"]))
    assert result.kind == "pdf"
    assert "Aryan Giri" in result.text
    assert "FastAPI" in result.text


def test_pdf_without_text_layer_is_reported_not_guessed():
    with pytest.raises(ExtractError) as excinfo:
        extract("scan.pdf", make_blank_pdf())
    assert excinfo.value.code == "no_text"
    assert "scan" in str(excinfo.value).lower()


def test_docx_body_and_header_are_extracted():
    data = make_docx(
        ["Aryan Giri", "Experience", "Backend Intern at SkillCraft"],
        header_lines=["aryan@example.com"],
    )
    result = extract("resume.docx", data)
    assert result.kind == "docx"
    assert "Backend Intern at SkillCraft" in result.text
    assert "aryan@example.com" in result.text
    assert result.warnings


def test_plain_text_handles_utf8_and_windows_encoding():
    assert "Résumé" in extract("cv.txt", "Résumé".encode("utf-8")).text
    assert "Résumé" in extract("cv.txt", "Résumé".encode("cp1252")).text


def test_unsupported_and_legacy_formats_are_refused():
    with pytest.raises(ExtractError) as excinfo:
        extract("photo.png", b"\x89PNG\r\n")
    assert excinfo.value.code == "unsupported"

    with pytest.raises(ExtractError) as excinfo:
        extract("old.doc", b"\xd0\xcf\x11\xe0")
    assert excinfo.value.code == "unsupported"
    assert "docx" in str(excinfo.value)


def test_empty_and_oversized_files_are_refused():
    with pytest.raises(ExtractError) as excinfo:
        extract("cv.txt", b"")
    assert excinfo.value.code == "no_text"

    with pytest.raises(ExtractError) as excinfo:
        extract("cv.txt", b"a" * (8 * 1024 * 1024 + 1))
    assert excinfo.value.code == "too_large"


def test_broken_docx_zip_is_reported_cleanly():
    with pytest.raises(ExtractError) as excinfo:
        extract("cv.docx", b"not a zip at all")
    assert excinfo.value.code == "unreadable"


def test_pdf_ligature_glyphs_are_normalised():
    # Exported PDFs often carry ligature glyphs such as U+FB01 for "fi". The
    # cleaner runs on every extracted page, so check it there directly.
    cleaned = _clean("\ufb01ndings and of\ufb02ine con\ufb01guration")
    assert "findings" in cleaned
    assert "offline" in cleaned
    assert "configuration" in cleaned

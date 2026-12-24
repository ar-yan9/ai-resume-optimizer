from fastapi.testclient import TestClient

from app.main import app
from tests.fixtures import SAMPLE_JD, SAMPLE_RESUME, make_blank_pdf, make_docx, make_pdf

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["max_upload_mb"] == 8


def test_analyze_pdf_upload():
    response = client.post(
        "/api/analyze",
        files={"resume": ("resume.pdf", make_pdf(SAMPLE_RESUME.splitlines()), "application/pdf")},
        data={"job_description": SAMPLE_JD},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["resume"]["file_type"] == "pdf"
    assert body["resume"]["file_name"] == "resume.pdf"
    assert body["score"]["total_keywords"] > 0
    assert 0 <= body["score"]["keyword_overlap"] <= 100
    assert body["matched"]
    assert body["checks"]
    assert any("not a real ATS score" in line for line in body["disclaimers"])


def test_analyze_docx_upload():
    docx = make_docx(SAMPLE_RESUME.splitlines())
    response = client.post(
        "/api/analyze",
        files={
            "resume": (
                "resume.docx",
                docx,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        data={"job_description": SAMPLE_JD},
    )
    assert response.status_code == 200
    assert response.json()["resume"]["file_type"] == "docx"


def test_analyze_text_endpoint():
    response = client.post(
        "/api/analyze-text",
        json={"resume_text": SAMPLE_RESUME, "job_description": SAMPLE_JD},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["resume"]["file_type"] == "text"
    assert body["score"]["weighted_overlap"] > 0


def test_empty_job_description_is_rejected():
    response = client.post(
        "/api/analyze-text",
        json={"resume_text": SAMPLE_RESUME, "job_description": "   "},
    )
    assert response.status_code == 400
    assert "job description" in response.json()["detail"].lower()


def test_scanned_pdf_gets_a_clear_error():
    response = client.post(
        "/api/analyze",
        files={"resume": ("scan.pdf", make_blank_pdf(), "application/pdf")},
        data={"job_description": SAMPLE_JD},
    )
    assert response.status_code == 422
    assert "scan" in response.json()["detail"].lower()


def test_unsupported_upload_type_gets_415():
    response = client.post(
        "/api/analyze",
        files={"resume": ("photo.png", b"\x89PNG\r\n", "image/png")},
        data={"job_description": SAMPLE_JD},
    )
    assert response.status_code == 415


def test_missing_file_is_rejected_by_fastapi():
    response = client.post("/api/analyze", data={"job_description": SAMPLE_JD})
    assert response.status_code == 422

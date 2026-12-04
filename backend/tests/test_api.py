"""API + service tests. Gemini is always mocked — no network calls."""
import io

import pytest

from app.schemas import CustomizedResume
from app.services import gemini


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_parse_valid_pdf(client, sample_pdf_bytes):
    r = client.post("/api/resume/parse", files={"file": ("resume.pdf", sample_pdf_bytes, "application/pdf")})
    assert r.status_code == 200, r.text
    assert "Kushagra" in r.json()["text"]
    assert r.json()["word_count"] > 20


def test_parse_valid_docx(client, sample_docx_bytes):
    r = client.post("/api/resume/parse", files={"file": ("resume.docx", sample_docx_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")})
    assert r.status_code == 200, r.text
    assert "React" in r.json()["text"]


def test_parse_invalid_type(client):
    r = client.post("/api/resume/parse", files={"file": ("resume.txt", b"hello world", "text/plain")})
    assert r.status_code == 422


def test_parse_empty_pdf_text(client):
    # A valid PDF with almost no text -> empty-document error.
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import Paragraph, SimpleDocTemplate
    from reportlab.lib.styles import getSampleStyleSheet
    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=A4).build([Paragraph("Hi", getSampleStyleSheet()["Normal"])])
    r = client.post("/api/resume/parse", files={"file": ("empty.pdf", buf.getvalue(), "application/pdf")})
    assert r.status_code == 422


def test_parse_oversized(client, sample_pdf_bytes):
    big = sample_pdf_bytes + b"x" * (6 * 1024 * 1024)
    r = client.post("/api/resume/parse", files={"file": ("big.pdf", big, "application/pdf")})
    assert r.status_code == 422


def test_parse_corrupt_pdf(client):
    r = client.post("/api/resume/parse", files={"file": ("bad.pdf", b"not a pdf at all " * 10, "application/pdf")})
    assert r.status_code == 422


def test_customize_invalid_jd(client, sample_pdf_bytes):
    r = client.post("/api/resume/customize", json={"resume_text": "x" * 100, "job_description": "too short"})
    assert r.status_code == 422


def _mock_customize(monkeypatch, sample_resume_json):
    monkeypatch.setattr(
        gemini, "customize_resume_with_gemini",
        lambda *a, **k: CustomizedResume.model_validate(sample_resume_json),
    )


def test_customize_success_mocked(client, monkeypatch, sample_resume_json, job_description):
    _mock_customize(monkeypatch, sample_resume_json)
    from tests.conftest import SAMPLE_TEXT
    r = client.post("/api/resume/customize", json={
        "resume_text": SAMPLE_TEXT, "job_description": job_description,
        "sections": ["summary", "skills", "experience", "projects"],
    })
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["customized_resume"]["contact"]["name"] == "Kushagra Sharma"
    assert 0 <= body["original_score"] <= 100
    assert 0 <= body["customized_score"] <= 100
    assert "python" in body["matching_keywords"]


def test_customize_preserves_unselected_sections(client, monkeypatch, sample_resume_json, job_description):
    # The route passes the selected sections to Gemini; assert the mock receives only them.
    seen = {}
    def fake(resume_text, jd, sections):
        seen["sections"] = sections
        return CustomizedResume.model_validate(sample_resume_json)
    monkeypatch.setattr(gemini, "customize_resume_with_gemini", fake)
    from tests.conftest import SAMPLE_TEXT
    r = client.post("/api/resume/customize", json={
        "resume_text": SAMPLE_TEXT, "job_description": job_description, "sections": ["summary"],
    })
    assert r.status_code == 200
    assert seen["sections"] == ["summary"]


def test_customize_llm_failure(client, monkeypatch, job_description):
    monkeypatch.setattr(gemini, "customize_resume_with_gemini",
                        lambda *a, **k: (_ for _ in ()).throw(gemini.LLMError("Gemini down", status=502)))
    from tests.conftest import SAMPLE_TEXT
    r = client.post("/api/resume/customize", json={"resume_text": SAMPLE_TEXT, "job_description": job_description})
    assert r.status_code == 502


def test_customize_malformed_llm_json(monkeypatch):
    monkeypatch.setattr(gemini, "_call_gemini", lambda prompt: "this is not json {{{")
    with pytest.raises(gemini.LLMError):
        gemini.customize_resume_with_gemini("x" * 100, "y" * 200, ["summary"])


def test_export_pdf_docx_txt(client, sample_resume_json):
    for fmt, ctype in [("pdf", "application/pdf"), ("docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"), ("txt", "text/plain")]:
        r = client.post("/api/resume/export", json={"resume": sample_resume_json, "format": fmt})
        assert r.status_code == 200, r.text
        assert ctype in r.headers["content-type"]
        assert len(r.content) > 100
        if fmt == "pdf":
            assert r.content[:4] == b"%PDF"
        if fmt == "docx":
            assert r.content[:2] == b"PK"
        if fmt == "txt":
            assert b"KUSHAGRA" in r.content


def test_export_rejects_path_traversal_filename(client, sample_resume_json):
    r = client.post("/api/resume/export", json={"resume": sample_resume_json, "format": "txt", "filename": "../../etc/passwd"})
    assert r.status_code == 200
    assert ".." not in r.headers["content-disposition"]


def test_cover_letter_mocked(client, monkeypatch, job_description):
    monkeypatch.setattr(gemini, "generate_cover_letter_with_gemini", lambda *a, **k: "Dear Hiring Manager, I am excited to apply...")
    from tests.conftest import SAMPLE_TEXT
    r = client.post("/api/resume/cover-letter", json={"resume_text": SAMPLE_TEXT, "job_description": job_description, "company_name": "ThePrepLab"})
    assert r.status_code == 200
    assert "Hiring Manager" in r.json()["cover_letter"]


def test_scoring():
    from app.services.scoring import compute_scores, extract_keywords
    jd = "Python FastAPI React PostgreSQL Docker AWS pytest"
    orig = "Python React developer"
    custom = "Python FastAPI React PostgreSQL Docker developer"
    out = compute_scores(orig, custom, jd)
    assert out["customized_score"] >= out["original_score"]
    assert "docker" in out["matching_keywords"]
    assert "aws" in out["missing_keywords"]
    assert 0 <= out["skill_coverage"] <= 100
    assert extract_keywords("The Python developer") == {"python", "developer"}

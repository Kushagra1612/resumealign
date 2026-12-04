import io
import os

import pytest
from docx import Document
from fastapi.testclient import TestClient
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph, SimpleDocTemplate
from reportlab.lib.styles import getSampleStyleSheet

os.environ.setdefault("GEMINI_API_KEY", "test-key")
os.environ.setdefault("ALLOWED_ORIGINS", "http://localhost:3000")

from app.main import app  # noqa: E402

SAMPLE_TEXT = """Kushagra Sharma
kushagra@example.com | +91 98765 43210 | Bengaluru, India

PROFESSIONAL SUMMARY
Full-stack developer with 3 years of experience building web applications with React and Python.

TECHNICAL SKILLS
Python, React, TypeScript, FastAPI, PostgreSQL

EXPERIENCE
Software Engineer - Innovista Labs - 2022-Present
- Built a dashboard used by 200 users
- Improved API response time by 30%

PROJECTS
ResumeAlign - Resume customizer
- Built with Next.js and FastAPI

EDUCATION
B.Tech Computer Science - IIT Delhi - 2018-2022
"""


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def sample_pdf_bytes():
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()
    doc.build([Paragraph(line or "<br/>", styles["Normal"]) for line in SAMPLE_TEXT.splitlines()])
    return buf.getvalue()


@pytest.fixture
def sample_docx_bytes():
    buf = io.BytesIO()
    doc = Document()
    for line in SAMPLE_TEXT.splitlines():
        doc.add_paragraph(line)
    doc.save(buf)
    return buf.getvalue()


@pytest.fixture
def sample_resume_json():
    return {
        "contact": {"name": "Kushagra Sharma", "email": "kushagra@example.com"},
        "summary": "Full-stack developer skilled in Python, React and FastAPI.",
        "skills": ["Python", "React", "TypeScript", "FastAPI"],
        "experience": [{"title": "Software Engineer", "company": "Innovista Labs",
                        "dates": "2022-Present", "bullets": ["Built a dashboard used by 200 users."]}],
        "projects": [],
        "education": [{"degree": "B.Tech Computer Science", "institution": "IIT Delhi", "dates": "2018-2022"}],
        "certifications": [],
    }


@pytest.fixture
def job_description():
    return (
        "We are hiring a Full Stack Developer with strong Python, FastAPI and React "
        "experience. You will build REST APIs, work with PostgreSQL, write tests with "
        "pytest, and deploy with Docker and AWS. Experience with TypeScript is required."
    )

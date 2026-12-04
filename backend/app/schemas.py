"""Pydantic schemas — the contract between frontend, backend and Gemini.

Every Gemini response is validated against CustomizedResume before it
reaches the client, so a malformed model reply becomes a 502, not a
half-broken page.
"""
from enum import Enum

from pydantic import BaseModel, Field, field_validator


class SectionName(str, Enum):
    summary = "summary"
    skills = "skills"
    experience = "experience"
    projects = "projects"


class ContactInfo(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    linkedin: str = ""
    website: str = ""


class ExperienceItem(BaseModel):
    title: str = ""
    company: str = ""
    location: str = ""
    dates: str = ""
    bullets: list[str] = Field(default_factory=list)


class ProjectItem(BaseModel):
    name: str = ""
    description: str = ""
    technologies: list[str] = Field(default_factory=list)
    bullets: list[str] = Field(default_factory=list)


class EducationItem(BaseModel):
    degree: str = ""
    institution: str = ""
    dates: str = ""
    details: str = ""


class CustomizedResume(BaseModel):
    contact: ContactInfo = Field(default_factory=ContactInfo)
    summary: str = ""
    skills: list[str] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    education: list[EducationItem] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


class ChangeItem(BaseModel):
    section: str
    change_type: str  # added | removed | modified
    text: str


class ParseResponse(BaseModel):
    filename: str
    text: str
    char_count: int
    word_count: int
    sections: dict[str, str] = Field(default_factory=dict)


class CustomizeRequest(BaseModel):
    resume_text: str = Field(min_length=50, max_length=20000)
    job_description: str = Field(min_length=100, max_length=15000)
    sections: list[SectionName] = Field(
        default_factory=lambda: [
            SectionName.summary,
            SectionName.skills,
            SectionName.experience,
            SectionName.projects,
        ]
    )

    @field_validator("resume_text", "job_description")
    @classmethod
    def strip_and_check(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("must not be blank")
        return v


class CustomizeResponse(BaseModel):
    customized_resume: CustomizedResume
    original_score: float
    customized_score: float
    matching_keywords: list[str]
    missing_keywords: list[str]
    skill_coverage: float
    changes: list[ChangeItem] = Field(default_factory=list)


class ExportRequest(BaseModel):
    resume: CustomizedResume
    format: str = Field(pattern=r"^(pdf|docx|txt)$")
    filename: str = "ResumeAlign_Resume"

    @field_validator("filename")
    @classmethod
    def safe_filename(cls, v: str) -> str:
        # Prevent path traversal: keep only alphanumerics, dash, underscore.
        cleaned = "".join(c for c in v if c.isalnum() or c in ("-", "_")).strip("_-") or "ResumeAlign_Resume"
        return cleaned[:80]


class CoverLetterRequest(BaseModel):
    resume_text: str = Field(min_length=50, max_length=20000)
    job_description: str = Field(min_length=100, max_length=15000)
    company_name: str = Field(default="", max_length=200)
    role_title: str = Field(default="", max_length=200)


class CoverLetterResponse(BaseModel):
    cover_letter: str

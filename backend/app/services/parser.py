"""Resume text extraction for PDF and DOCX.

Design notes:
- Files are read from memory only; nothing is written to disk or stored.
- Magic-byte checks catch renamed files (e.g. a .txt saved as .pdf).
- pdfplumber raises on encrypted PDFs; python-docx raises on corrupt
  zip containers. Both are converted to ValueError with a user-facing
  message by the route layer.
- A scanned PDF (images only) yields no extractable text — that is
  reported as an empty-document error, not silently accepted.
"""
import io
import re

import pdfplumber
from docx import Document

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
# Canonical section headings, matched case-insensitively at line start.
SECTION_HEADINGS = [
    "professional summary", "summary", "profile", "objective",
    "technical skills", "skills", "core skills",
    "experience", "work experience", "professional experience", "employment",
    "projects", "personal projects",
    "education", "academic background",
    "certifications", "certificates", "licenses",
]


def detect_extension(filename: str) -> str:
    lower = (filename or "").lower()
    if lower.endswith(".pdf"):
        return ".pdf"
    if lower.endswith(".docx"):
        return ".docx"
    return ""


def validate_file_bytes(data: bytes, filename: str, max_bytes: int) -> str:
    """Return the extension, or raise ValueError with a user-facing reason."""
    if not data:
        raise ValueError("The uploaded file is empty.")
    if len(data) > max_bytes:
        raise ValueError(
            f"File is {len(data) / (1024 * 1024):.1f} MB, over the "
            f"{max_bytes // (1024 * 1024)} MB limit."
        )
    ext = detect_extension(filename)
    if not ext:
        raise ValueError("Only PDF and DOCX files are supported.")
    if ext == ".pdf" and not data[:4] == b"%PDF":
        raise ValueError("This file is not a valid PDF (missing PDF header).")
    if ext == ".docx" and not data[:2] == b"PK":
        raise ValueError("This file is not a valid DOCX file.")
    return ext


def extract_pdf_text(data: bytes) -> str:
    try:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            pages = []
            for page in pdf.pages:
                pages.append(page.extract_text() or "")
    except Exception as exc:  # encrypted / corrupt PDFs surface here
        raise ValueError(
            "Could not read this PDF. It may be encrypted, corrupted, "
            "or password-protected."
        ) from exc
    return "\n".join(pages)


def extract_docx_text(data: bytes) -> str:
    try:
        doc = Document(io.BytesIO(data))
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    parts.append(cell.text)
    except Exception as exc:
        raise ValueError("Could not read this DOCX file. It may be corrupted.") from exc
    return "\n".join(parts)


def extract_text(data: bytes, filename: str, max_bytes: int) -> str:
    ext = validate_file_bytes(data, filename, max_bytes)
    text = extract_pdf_text(data) if ext == ".pdf" else extract_docx_text(data)
    # Normalise whitespace but keep line breaks for section splitting.
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) < 50:
        raise ValueError(
            "No readable text was found in this document. Scanned or "
            "image-only resumes cannot be processed — please upload a "
            "text-based PDF or DOCX."
        )
    return text


def split_sections(text: str) -> dict[str, str]:
    """Heuristic split on known headings. Unknown text goes to 'other'."""
    lines = text.splitlines()
    sections: dict[str, list[str]] = {}
    current = "other"
    sections[current] = []
    heading_re = re.compile(
        r"^(" + "|".join(re.escape(h) for h in SECTION_HEADINGS) + r")\s*:?\s*$",
        re.IGNORECASE,
    )
    for line in lines:
        m = heading_re.match(line.strip())
        if m:
            current = m.group(1).lower()
            sections.setdefault(current, [])
        else:
            sections[current].append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items() if "\n".join(v).strip()}

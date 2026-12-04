"""Export a CustomizedResume to PDF, DOCX or plain text.

Exports are deliberately plain and ATS-friendly: selectable text,
readable Helvetica / Calibri, 0.75-inch margins, no graphics, no
skill bars, no tables used for layout in the PDF.
"""
import io

from docx import Document
from docx.shared import Pt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate

from ..schemas import CustomizedResume


def resume_to_text(resume: CustomizedResume) -> str:
    lines: list[str] = []
    c = resume.contact
    if c.name:
        lines.append(c.name.upper())
    contact_bits = [x for x in [c.email, c.phone, c.location, c.linkedin, c.website] if x]
    if contact_bits:
        lines.append(" | ".join(contact_bits))
    lines.append("")
    if resume.summary:
        lines += ["PROFESSIONAL SUMMARY", resume.summary, ""]
    if resume.skills:
        lines += ["TECHNICAL SKILLS", ", ".join(resume.skills), ""]
    if resume.experience:
        lines.append("EXPERIENCE")
        for e in resume.experience:
            header = " - ".join(x for x in [e.title, e.company, e.dates] if x)
            if header:
                lines.append(header)
            for b in e.bullets:
                lines.append(f"• {b}")
        lines.append("")
    if resume.projects:
        lines.append("PROJECTS")
        for p in resume.projects:
            lines.append(p.name)
            if p.description:
                lines.append(p.description)
            for b in p.bullets:
                lines.append(f"• {b}")
        lines.append("")
    if resume.education:
        lines.append("EDUCATION")
        for ed in resume.education:
            lines.append(" - ".join(x for x in [ed.degree, ed.institution, ed.dates] if x))
            if ed.details:
                lines.append(ed.details)
        lines.append("")
    if resume.certifications:
        lines += ["CERTIFICATIONS", ", ".join(resume.certifications), ""]
    return "\n".join(lines).strip() + "\n"


def export_pdf(resume: CustomizedResume) -> bytes:
    buf = io.BytesIO()
    styles = getSampleStyleSheet()
    title = ParagraphStyle("Title2", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=18, spaceAfter=2 * mm)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11, spaceBefore=5 * mm, spaceAfter=2 * mm, textColor="#1e293b")
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=10, leading=14, spaceAfter=1.5 * mm)
    bullet = ParagraphStyle("Bullet", parent=body, leftIndent=10, bulletIndent=4, spaceAfter=1 * mm)
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=54, rightMargin=54, topMargin=48, bottomMargin=48,
                            title="Resume", author=resume.contact.name or "ResumeAlign")
    story = []
    c = resume.contact
    if c.name:
        story.append(Paragraph(c.name, title))
    bits = [x for x in [c.email, c.phone, c.location, c.linkedin, c.website] if x]
    if bits:
        story.append(Paragraph(" | ".join(bits), body))
    if resume.summary:
        story += [Paragraph("Professional Summary", h2), Paragraph(resume.summary, body)]
    if resume.skills:
        story += [Paragraph("Technical Skills", h2), Paragraph(", ".join(resume.skills), body)]
    if resume.experience:
        story.append(Paragraph("Experience", h2))
        for e in resume.experience:
            header = " — ".join(x for x in [e.title, e.company, e.dates] if x)
            block = []
            if header:
                block.append(Paragraph(f"<b>{header}</b>", body))
            for b in e.bullets:
                block.append(Paragraph(b, bullet, bulletText="•"))
            story.append(KeepTogether(block))
    if resume.projects:
        story.append(Paragraph("Projects", h2))
        for p in resume.projects:
            block = [Paragraph(f"<b>{p.name}</b>", body)]
            if p.description:
                block.append(Paragraph(p.description, body))
            for b in p.bullets:
                block.append(Paragraph(b, bullet, bulletText="•"))
            story.append(KeepTogether(block))
    if resume.education:
        story.append(Paragraph("Education", h2))
        for ed in resume.education:
            story.append(Paragraph(" — ".join(x for x in [ed.degree, ed.institution, ed.dates] if x), body))
            if ed.details:
                story.append(Paragraph(ed.details, body))
    if resume.certifications:
        story += [Paragraph("Certifications", h2), Paragraph(", ".join(resume.certifications), body)]
    doc.build(story)
    return buf.getvalue()


def export_docx(resume: CustomizedResume) -> bytes:
    doc = Document()
    for section in doc.sections:
        section.top_margin = Pt(54)
        section.bottom_margin = Pt(54)
        section.left_margin = Pt(54)
        section.right_margin = Pt(54)
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    c = resume.contact
    if c.name:
        doc.add_heading(c.name, level=0)
    bits = [x for x in [c.email, c.phone, c.location, c.linkedin, c.website] if x]
    if bits:
        doc.add_paragraph(" | ".join(bits))
    if resume.summary:
        doc.add_heading("Professional Summary", level=1)
        doc.add_paragraph(resume.summary)
    if resume.skills:
        doc.add_heading("Technical Skills", level=1)
        doc.add_paragraph(", ".join(resume.skills))
    if resume.experience:
        doc.add_heading("Experience", level=1)
        for e in resume.experience:
            header = " — ".join(x for x in [e.title, e.company, e.dates] if x)
            if header:
                doc.add_paragraph(header).runs[0].bold = True
            for b in e.bullets:
                doc.add_paragraph(b, style="List Bullet")
    if resume.projects:
        doc.add_heading("Projects", level=1)
        for p in resume.projects:
            doc.add_paragraph(p.name).runs[0].bold = True
            if p.description:
                doc.add_paragraph(p.description)
            for b in p.bullets:
                doc.add_paragraph(b, style="List Bullet")
    if resume.education:
        doc.add_heading("Education", level=1)
        for ed in resume.education:
            doc.add_paragraph(" — ".join(x for x in [ed.degree, ed.institution, ed.dates] if x))
            if ed.details:
                doc.add_paragraph(ed.details)
    if resume.certifications:
        doc.add_heading("Certifications", level=1)
        doc.add_paragraph(", ".join(resume.certifications))
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def export_resume(resume: CustomizedResume, fmt: str) -> tuple[bytes, str, str]:
    """Return (bytes, media_type, file_extension)."""
    if fmt == "pdf":
        return export_pdf(resume), "application/pdf", "pdf"
    if fmt == "docx":
        return (
            export_docx(resume),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "docx",
        )
    return resume_to_text(resume).encode("utf-8"), "text/plain; charset=utf-8", "txt"

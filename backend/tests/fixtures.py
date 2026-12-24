"""Builders for real, minimal PDF and DOCX files used by the tests.

These write actual file formats, so the extraction code is tested against
files rather than against hand-made strings.
"""

from __future__ import annotations

import io
import zipfile


def make_pdf(lines) -> bytes:
    """A one-page PDF whose text is drawn with the standard Helvetica font."""
    content = ["BT", "/F1 11 Tf", "14 TL", "60 760 Td"]
    for index, line in enumerate(lines):
        escaped = line.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")
        if index:
            content.append("T*")
        content.append(f"({escaped}) Tj")
    content.append("ET")
    stream = "\n".join(content).encode("latin-1")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]

    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref_at = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode()
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode()
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_at}\n%%EOF\n"
    ).encode()
    return bytes(out)


def make_blank_pdf() -> bytes:
    """A one-page PDF with no text at all, like a scan."""
    return make_pdf([])


_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def _paragraphs(lines) -> str:
    parts = []
    for line in lines:
        safe = (
            line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        )
        parts.append(f'<w:p><w:r><w:t xml:space="preserve">{safe}</w:t></w:r></w:p>')
    return "".join(parts)


def make_docx(lines, header_lines=None) -> bytes:
    """A minimal but valid .docx with body paragraphs and an optional header."""
    document = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f"<w:document {_W}><w:body>{_paragraphs(lines)}</w:body></w:document>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", rels)
        archive.writestr("word/document.xml", document)
        if header_lines:
            archive.writestr(
                "word/header1.xml",
                f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr {_W}>{_paragraphs(header_lines)}</w:hdr>',
            )
    return buffer.getvalue()


SAMPLE_RESUME = """Aryan Giri
Bengaluru, India | aryan@example.com | +91 98765 43210
github.com/ar-yan9

Summary
Backend developer working with Python and FastAPI.

Experience
Backend Intern, SkillCraft Technologies (Aug 2025 - Nov 2025)
- Built REST APIs with Python and FastAPI
- Wrote pytest tests and Docker Compose setup for local development

Projects
AI Resume Optimizer - React frontend with a FastAPI backend
- Parses PDF resumes and compares them with a job description

Skills
Python, FastAPI, SQL, PostgreSQL, React, TypeScript, Docker, Git, pytest

Education
MCA, Christ University, 2024 - 2026
"""

SAMPLE_JD = """Backend Developer Intern

We are looking for a backend developer intern with strong Python skills.
You will build REST APIs with FastAPI, work with PostgreSQL and write pytest tests.
Experience with Docker and Git is expected. React or TypeScript knowledge is a plus.
Python Python FastAPI PostgreSQL
"""

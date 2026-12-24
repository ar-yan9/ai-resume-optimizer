"""Resume text extraction for PDF, DOCX and plain text files.

Only local libraries are used: pypdf for PDF and the standard library
(zipfile + ElementTree) for DOCX. Extraction returns whatever text the file
actually carries. A PDF that is a scan has no text layer, and that is reported
as a warning rather than guessed at.
"""

from __future__ import annotations

import io
import re
import unicodedata
import zipfile
from dataclasses import dataclass, field
from typing import List

from pypdf import PdfReader
from pypdf.errors import PdfReadError

MAX_BYTES = 8 * 1024 * 1024  # 8 MB is far beyond any resume
SUPPORTED_SUFFIXES = (".pdf", ".docx", ".txt", ".md")
_W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class ExtractError(ValueError):
    """Raised when a file cannot be read as a resume."""

    def __init__(self, message: str, code: str = "unreadable") -> None:
        super().__init__(message)
        self.code = code


@dataclass
class ExtractResult:
    text: str
    kind: str
    warnings: List[str] = field(default_factory=list)


def _clean(text: str) -> str:
    # NFKC turns PDF ligature glyphs into their letters ("ﬁndings" -> "findings"),
    # which otherwise break keyword matching on real exported PDFs.
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _suffix(filename: str) -> str:
    name = (filename or "").lower().strip()
    dot = name.rfind(".")
    return name[dot:] if dot >= 0 else ""


def extract_pdf(data: bytes) -> ExtractResult:
    warnings: List[str] = []
    try:
        reader = PdfReader(io.BytesIO(data))
    except PdfReadError as exc:
        raise ExtractError(f"Could not read this PDF: {exc}", "unreadable") from exc
    except Exception as exc:  # pragma: no cover - defensive
        raise ExtractError(f"Could not read this PDF: {exc}", "unreadable") from exc

    if getattr(reader, "is_encrypted", False):
        try:
            reader.decrypt("")
        except Exception as exc:
            raise ExtractError(
                "This PDF is password protected. Save an unlocked copy and upload that.",
                "encrypted",
            ) from exc

    pages: List[str] = []
    try:
        for page in reader.pages:
            pages.append(page.extract_text() or "")
    except Exception as exc:  # pragma: no cover - defensive
        raise ExtractError(f"Could not read the pages of this PDF: {exc}", "unreadable") from exc

    text = _clean("\n".join(pages))
    if not text:
        raise ExtractError(
            "This PDF has no selectable text. It looks like a scan or an image-only export, "
            "so there is nothing to analyse. Upload a PDF exported from the original document, "
            "or a DOCX/TXT file.",
            "no_text",
        )
    if len(text) < 80:
        warnings.append(
            "Very little text came out of this PDF. If the resume is longer than this, "
            "it may be partly an image."
        )
    return ExtractResult(text=text, kind="pdf", warnings=warnings)


def _docx_paragraphs(xml_bytes: bytes) -> List[str]:
    import xml.etree.ElementTree as ET

    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return []
    out: List[str] = []
    for paragraph in root.iter(f"{_W_NS}p"):
        parts: List[str] = []
        for node in paragraph.iter():
            if node.tag == f"{_W_NS}t" and node.text:
                parts.append(node.text)
            elif node.tag == f"{_W_NS}tab":
                parts.append("\t")
            elif node.tag in (f"{_W_NS}br", f"{_W_NS}cr"):
                parts.append("\n")
        line = "".join(parts).strip()
        if line:
            out.append(line)
    return out


def extract_docx(data: bytes) -> ExtractResult:
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as exc:
        raise ExtractError(
            "This file is not a valid .docx. If it is an old .doc file, save it as .docx or PDF first.",
            "unreadable",
        ) from exc

    names = archive.namelist()
    if "word/document.xml" not in names:
        raise ExtractError("This .docx has no document body to read.", "unreadable")

    body = _docx_paragraphs(archive.read("word/document.xml"))
    extras: List[str] = []
    for name in sorted(names):
        if re.fullmatch(r"word/(header|footer)\d*\.xml", name):
            extras.extend(_docx_paragraphs(archive.read(name)))

    text = _clean("\n".join(extras + body) if extras else "\n".join(body))
    if not text:
        raise ExtractError(
            "No text found in this .docx. If the resume is inside images or text boxes, "
            "export it as a PDF instead.",
            "no_text",
        )
    warnings = [
        "DOCX text comes from paragraphs, headers and footers. Word tables and text boxes "
        "keep their text but lose their layout."
    ]
    return ExtractResult(text=text, kind="docx", warnings=warnings)


def extract_plain(data: bytes) -> ExtractResult:
    # A BOM is the only reliable sign of UTF-16; without one, UTF-16 decoding
    # "succeeds" on arbitrary bytes and produces garbage.
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        encodings = ("utf-16",)
    else:
        encodings = ("utf-8-sig", "cp1252", "latin-1")
    text = None
    for encoding in encodings:
        try:
            text = data.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    if text is None:  # pragma: no cover - latin-1 never fails
        raise ExtractError("Could not decode this text file.", "unreadable")
    cleaned = _clean(text)
    if not cleaned:
        raise ExtractError("This file is empty.", "no_text")
    return ExtractResult(text=cleaned, kind="text")


def extract(filename: str, data: bytes) -> ExtractResult:
    """Extract resume text from an uploaded file."""
    if not data:
        raise ExtractError("The uploaded file is empty.", "no_text")
    if len(data) > MAX_BYTES:
        raise ExtractError("That file is larger than 8 MB. Upload the resume itself.", "too_large")

    suffix = _suffix(filename)
    if suffix == ".pdf":
        return extract_pdf(data)
    if suffix == ".docx":
        return extract_docx(data)
    if suffix in (".txt", ".md"):
        return extract_plain(data)
    if suffix == ".doc":
        raise ExtractError(
            "The old binary .doc format is not supported. Save the file as .docx or PDF.",
            "unsupported",
        )
    raise ExtractError(
        "Unsupported file type. Upload a PDF, DOCX or TXT resume.", "unsupported"
    )

"""Document parsers for PDF, DOCX, TXT, and Markdown.

Each parser returns a list of (page_number, text) tuples so that the
chunker can attach page-level metadata to each chunk.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import List, Tuple

# ---------------------------------------------------------------------------
# Type alias
# ---------------------------------------------------------------------------
PagedText = List[Tuple[int | None, str]]  # (page_number | None, text)
# Minimum total extracted chars to treat PDF text extraction as successful.
_MIN_PDF_TEXT_CHARS = 40


def parse_document(path: str | os.PathLike) -> PagedText:
    """Dispatch to the appropriate parser based on file extension.

    Returns a list of (page, text) tuples.  Plain-text formats return a
    single tuple with page=None.
    """
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".pdf":
        return _parse_pdf(p)
    elif suffix == ".docx":
        return _parse_docx(p)
    elif suffix in {".txt", ".md", ".markdown"}:
        return _parse_text(p)
    else:
        raise ValueError(f"Unsupported file type: {suffix!r}")


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------

def _parse_pdf(path: Path) -> PagedText:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise ImportError("pypdf is required for PDF parsing: pip install pypdf") from exc

    reader = PdfReader(str(path))
    pages: PagedText = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append((i, text))

    if _ocr_enabled() and _is_near_empty_pdf_text(pages):
        return _parse_pdf_with_ocr(path)
    return pages


def _parse_pdf_with_ocr(path: Path) -> PagedText:
    try:
        from pdf2image import convert_from_path
        import pytesseract
    except ImportError as exc:
        raise ImportError(
            "OCR fallback requires pdf2image and pytesseract: "
            "pip install pdf2image pytesseract"
        ) from exc

    dpi = _env_int("OCR_DPI", 300)
    lang = os.getenv("OCR_LANG", "eng").strip() or "eng"

    images = convert_from_path(str(path), dpi=dpi)
    pages: PagedText = []
    for i, image in enumerate(images, start=1):
        text = pytesseract.image_to_string(image, lang=lang) or ""
        if text.strip():
            pages.append((i, text))
    return pages


def _ocr_enabled() -> bool:
    return os.getenv("ENABLE_OCR", "").strip().lower() in {"1", "true", "yes", "on"}


def _is_near_empty_pdf_text(pages: PagedText) -> bool:
    return sum(len(text.strip()) for _, text in pages) < _MIN_PDF_TEXT_CHARS


def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if not value:
        return default
    try:
        return int(value)
    except ValueError:
        return default


# ---------------------------------------------------------------------------
# DOCX
# ---------------------------------------------------------------------------

def _parse_docx(path: Path) -> PagedText:
    try:
        from docx import Document
    except ImportError as exc:
        raise ImportError(
            "python-docx is required for DOCX parsing: pip install python-docx"
        ) from exc

    doc = Document(str(path))
    parts: list[str] = []

    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text)

    # Also extract table cells
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    parts.append(cell.text)

    return [(None, "\n\n".join(parts))]


# ---------------------------------------------------------------------------
# Plain text / Markdown
# ---------------------------------------------------------------------------

def _parse_text(path: Path) -> PagedText:
    text = path.read_text(encoding="utf-8", errors="replace")
    return [(None, text)]

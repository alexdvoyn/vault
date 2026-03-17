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
    return pages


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

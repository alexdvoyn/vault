"""Tests for citation formatting in the retriever."""
import pytest

from packages.core.retriever import Citation


def test_citation_as_dict():
    c = Citation(
        file_path="/docs/contract.pdf",
        chunk_index=2,
        page=5,
        excerpt="The indemnification clause states that...",
        score=0.123456,
    )
    d = c.as_dict()
    assert d["file_path"] == "/docs/contract.pdf"
    assert d["chunk_index"] == 2
    assert d["page"] == 5
    assert "indemnification" in d["excerpt"]
    assert d["score"] == round(0.123456, 4)


def test_citation_excerpt_truncated():
    long_text = "x" * 500
    c = Citation(
        file_path="file.txt",
        chunk_index=0,
        page=None,
        excerpt=long_text,
        score=0.0,
    )
    d = c.as_dict()
    assert len(d["excerpt"]) <= 300


def test_citation_no_page():
    c = Citation(
        file_path="readme.md",
        chunk_index=0,
        page=None,
        excerpt="Some text.",
        score=1.0,
    )
    assert c.as_dict()["page"] is None

"""Tests for document parsers (plain text and Markdown)."""
import textwrap
from pathlib import Path

import pytest

from packages.core.parsers import parse_document


def test_parse_txt(tmp_path: Path):
    f = tmp_path / "test.txt"
    f.write_text("Hello, world!\nLine two.")
    result = parse_document(f)
    assert len(result) == 1
    page, text = result[0]
    assert page is None
    assert "Hello, world!" in text


def test_parse_md(tmp_path: Path):
    f = tmp_path / "notes.md"
    f.write_text("# Title\n\nSome **markdown** content.")
    result = parse_document(f)
    assert len(result) == 1
    _, text = result[0]
    assert "Title" in text
    assert "markdown" in text


def test_parse_markdown_alias(tmp_path: Path):
    f = tmp_path / "notes.markdown"
    f.write_text("Content here.")
    result = parse_document(f)
    assert result[0][1] == "Content here."


def test_unsupported_extension(tmp_path: Path):
    f = tmp_path / "file.xyz"
    f.write_text("data")
    with pytest.raises(ValueError, match="Unsupported file type"):
        parse_document(f)


def test_empty_txt(tmp_path: Path):
    f = tmp_path / "empty.txt"
    f.write_text("")
    result = parse_document(f)
    assert result[0][1] == ""

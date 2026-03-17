"""Tests for the text chunker."""
import pytest
from packages.core.chunker import Chunk, chunk_text


def test_empty_text():
    assert chunk_text("", "test.txt") == []


def test_whitespace_only():
    assert chunk_text("   \n\n  ", "test.txt") == []


def test_short_text_single_chunk():
    text = "This is a short document."
    chunks = chunk_text(text, "test.txt")
    assert len(chunks) == 1
    assert isinstance(chunks[0], Chunk)
    assert chunks[0].file_path == "test.txt"
    assert chunks[0].chunk_index == 0
    assert "short document" in chunks[0].text


def test_chunk_metadata_fields():
    text = "Hello world. " * 20
    chunks = chunk_text(text, "/docs/file.txt")
    assert all(c.file_path == "/docs/file.txt" for c in chunks)
    assert all(isinstance(c.chunk_index, int) for c in chunks)
    assert all(c.char_start >= 0 for c in chunks)
    assert all(c.char_end > c.char_start for c in chunks)


def test_long_text_produces_multiple_chunks():
    # Create text that definitely exceeds 512 tokens
    paragraph = "The quick brown fox jumps over the lazy dog. " * 15
    text = (paragraph + "\n\n") * 10
    chunks = chunk_text(text, "long.txt", chunk_size=128, overlap=16)
    assert len(chunks) > 1


def test_page_metadata_passed_through():
    text = "Page content here. " * 5
    chunks = chunk_text(text, "doc.pdf", page=3)
    assert all(c.page == 3 for c in chunks)


def test_as_dict():
    text = "Simple text for dict test."
    chunks = chunk_text(text, "file.md")
    d = chunks[0].as_dict()
    assert "text" in d
    assert "file_path" in d
    assert "chunk_index" in d
    assert "char_start" in d
    assert "char_end" in d
    assert "page" in d


def test_overlap_carries_context():
    """Verify that consecutive chunks share some text (overlap)."""
    sentences = [f"This is sentence number {i}. It has some extra content for testing." for i in range(50)]
    text = "\n\n".join(sentences)
    chunks = chunk_text(text, "overlap.txt", chunk_size=64, overlap=8)
    if len(chunks) > 1:
        # The second chunk should contain some text from the first
        first_words = chunks[0].text.split()[-3:]
        second_text = chunks[1].text
        assert any(w in second_text for w in first_words)

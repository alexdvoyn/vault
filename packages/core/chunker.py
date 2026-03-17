"""Text chunking utilities.

Splits a document into overlapping token-based chunks so that each chunk
fits comfortably inside the context window and preserves enough context
for accurate retrieval.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import List

_CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "512"))
_CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "64"))

# Token approximation: use word count as a proxy.
# ~0.75 words per token is a common rule of thumb; dividing word count by
# 0.75 gives a conservative upper-bound estimate that works fully offline.
_WORDS_PER_TOKEN = 0.75


def _token_len(text: str) -> int:
    """Approximate token count from word count (offline, no BPE needed)."""
    return max(1, int(len(text.split()) / _WORDS_PER_TOKEN))


@dataclass
class Chunk:
    """A single text chunk with source metadata."""

    text: str
    file_path: str
    chunk_index: int
    char_start: int
    char_end: int
    page: int | None = None
    metadata: dict = field(default_factory=dict)

    # Populated after embedding
    embedding: list[float] | None = None

    def as_dict(self) -> dict:
        return {
            "text": self.text,
            "file_path": self.file_path,
            "chunk_index": self.chunk_index,
            "char_start": self.char_start,
            "char_end": self.char_end,
            "page": self.page,
            "metadata": self.metadata,
        }


def chunk_text(
    text: str,
    file_path: str,
    page: int | None = None,
    chunk_size: int = _CHUNK_SIZE,
    overlap: int = _CHUNK_OVERLAP,
) -> List[Chunk]:
    """Split *text* into overlapping chunks of roughly *chunk_size* tokens.

    Strategy:
    1. Split on paragraph boundaries first (double-newline).
    2. If a paragraph is still too long, split by sentence.
    3. Pack sentences/paragraphs greedily into windows, adding an overlap
       suffix from the previous window to maintain context continuity.

    Returns a list of :class:`Chunk` objects.
    """
    if not text or not text.strip():
        return []

    # Sentence tokeniser (simple regex; good enough for most documents)
    _SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")

    paragraphs: list[str] = [p.strip() for p in re.split(r"\n{2,}", text) if p.strip()]

    # Expand paragraphs that are too large into individual sentences
    units: list[str] = []
    for para in paragraphs:
        if _token_len(para) <= chunk_size:
            units.append(para)
        else:
            sentences = _SENTENCE_RE.split(para)
            units.extend(s for s in sentences if s.strip())

    chunks: list[Chunk] = []
    current_parts: list[str] = []
    char_offset = 0

    def _flush(parts: list[str]) -> None:
        nonlocal char_offset
        combined = " ".join(parts)
        char_start = text.find(parts[0], char_offset) if parts else char_offset
        if char_start == -1:
            char_start = char_offset
        char_end = char_start + len(combined)
        chunks.append(
            Chunk(
                text=combined,
                file_path=file_path,
                chunk_index=len(chunks),
                char_start=char_start,
                char_end=char_end,
                page=page,
            )
        )
        char_offset = max(0, char_end - len(combined) // 4)

    for unit in units:
        current_len = _token_len(" ".join(current_parts)) if current_parts else 0
        unit_len = _token_len(unit)
        if current_parts and (current_len + unit_len) > chunk_size:
            _flush(current_parts)
            # Keep the last few words as overlap context
            all_words = " ".join(current_parts).split()
            overlap_words = all_words[-overlap:] if len(all_words) > overlap else all_words
            current_parts = [" ".join(overlap_words)] if overlap_words else []

        current_parts.append(unit)

    if current_parts:
        _flush(current_parts)

    return chunks

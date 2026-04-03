"""FAISS-backed vector store for local RAG.

Persists the index and chunk metadata to disk so that restarts do not
require re-indexing.
"""
from __future__ import annotations

import json
import os
import pickle
from pathlib import Path
from typing import List, Tuple

import faiss
import numpy as np

from .chunker import Chunk

_DEFAULT_PATH = os.getenv("VECTOR_STORE_PATH", "./data/vectorstore")


class VectorStore:
    """Manages a FAISS flat-L2 index plus serialised chunk metadata."""

    INDEX_FILE = "index.faiss"
    CHUNKS_FILE = "chunks.pkl"
    CHUNKS_VERSION_FILE = "chunks.version"
    META_FILE = "meta.json"
    CHUNKS_VERSION = 3

    def __init__(self, path: str | os.PathLike = _DEFAULT_PATH) -> None:
        self.path = Path(path)
        self.path.mkdir(parents=True, exist_ok=True)
        self._index: faiss.IndexFlatL2 | None = None
        self._chunks: List[Chunk] = []
        self._dim: int = 0
        self._load()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def add(self, chunks: List[Chunk]) -> None:
        """Add chunks (with embeddings populated) to the store."""
        if not chunks:
            return

        vectors = np.array(
            [c.embedding for c in chunks if c.embedding is not None],
            dtype=np.float32,
        )
        if vectors.ndim != 2 or vectors.shape[0] == 0:
            return

        if self._index is None:
            self._dim = vectors.shape[1]
            self._index = faiss.IndexFlatL2(self._dim)

        self._index.add(vectors)
        self._chunks.extend(c for c in chunks if c.embedding is not None)
        self._save()

    def search(
        self, query_vector: List[float], top_k: int = 5, matter_id: str = ""
    ) -> List[Tuple[Chunk, float]]:
        """Return the top-k most similar chunks with their L2 distances."""
        if self._index is None or self._index.ntotal == 0 or not matter_id:
            return []

        vec = np.array([query_vector], dtype=np.float32)
        results: List[Tuple[Chunk, float]] = []
        matter_chunk_count = len(self.get_chunks_by_matter(matter_id))
        if matter_chunk_count == 0:
            return []
        ratio = max(matter_chunk_count / self._index.ntotal, 0.01)
        factor = min(max(int(1 / ratio), 10), 100)
        candidate_k = min(max(top_k * factor, top_k), self._index.ntotal)

        while True:
            distances, indices = self._index.search(vec, candidate_k)
            results = []
            for dist, idx in zip(distances[0], indices[0]):
                if idx == -1:
                    continue
                chunk = self._chunks[idx]
                if chunk.metadata.get("matter_id") != matter_id:
                    continue
                results.append((chunk, float(dist)))
                if len(results) >= top_k:
                    return results
            if candidate_k >= self._index.ntotal:
                return results
            candidate_k = min(candidate_k * 2, self._index.ntotal)
        return results

    def clear_file(self, file_path: str, matter_id: str | None = None) -> int:
        """Remove all chunks belonging to *file_path*. Returns removed count."""
        before = len(self._chunks)
        self._chunks = [
            c
            for c in self._chunks
            if not (
                c.file_path == file_path
                and (matter_id is None or c.metadata.get("matter_id") == matter_id)
            )
        ]
        removed = before - len(self._chunks)
        if removed:
            self._rebuild_index()
            self._save()
        return removed

    def list_files(self) -> List[str]:
        """Return a deduplicated list of indexed file paths."""
        seen: set[str] = set()
        result: list[str] = []
        for c in self._chunks:
            if c.file_path not in seen:
                seen.add(c.file_path)
                result.append(c.file_path)
        return result

    def list_files_by_matter(self, matter_id: str) -> List[str]:
        """Return a deduplicated list of indexed file paths for a matter."""
        seen: set[str] = set()
        result: list[str] = []
        for c in self._chunks:
            if c.metadata.get("matter_id") != matter_id:
                continue
            if c.file_path not in seen:
                seen.add(c.file_path)
                result.append(c.file_path)
        return result

    def get_chunks_by_matter(self, matter_id: str, limit: int | None = None) -> List[Chunk]:
        """Return chunks for the given matter, optionally limited to N records."""
        chunks = [c for c in self._chunks if c.metadata.get("matter_id") == matter_id]
        return chunks if limit is None else chunks[:limit]

    @property
    def chunk_count(self) -> int:
        return len(self._chunks)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _rebuild_index(self) -> None:
        """Rebuild FAISS index from the current chunks list."""
        if not self._chunks:
            self._index = None
            return
        vectors = np.array(
            [c.embedding for c in self._chunks if c.embedding is not None],
            dtype=np.float32,
        )
        self._index = faiss.IndexFlatL2(vectors.shape[1])
        self._index.add(vectors)

    def _load(self) -> None:
        index_path = self.path / self.INDEX_FILE
        chunks_path = self.path / self.CHUNKS_FILE
        meta_path = self.path / self.META_FILE
        version_path = self.path / self.CHUNKS_VERSION_FILE
        if version_path.exists():
            try:
                stored_version = int(version_path.read_text(encoding="utf-8").strip())
            except (OSError, ValueError):
                stored_version = 1
        else:
            stored_version = 1
        if meta_path.exists():
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                if not meta.get("requires_matter_id", False):
                    stored_version = 1
            except (OSError, json.JSONDecodeError):
                stored_version = 1
        if stored_version < self.CHUNKS_VERSION:
            self._invalidate_store_files()
            return
        if index_path.exists() and chunks_path.exists():
            self._index = faiss.read_index(str(index_path))
            with open(chunks_path, "rb") as fh:
                self._chunks = pickle.load(fh)
            if self._chunks and self._chunks[0].embedding is not None:
                self._dim = len(self._chunks[0].embedding)

    def _invalidate_store_files(self) -> None:
        """Remove stale persisted files so store starts empty and requires reindex."""
        self._index = None
        self._chunks = []
        self._dim = 0
        for p in (
            self.path / self.INDEX_FILE,
            self.path / self.CHUNKS_FILE,
            self.path / self.META_FILE,
            self.path / self.CHUNKS_VERSION_FILE,
        ):
            if p.exists():
                p.unlink()

    def _save(self) -> None:
        if self._index is not None:
            faiss.write_index(self._index, str(self.path / self.INDEX_FILE))
        with open(self.path / self.CHUNKS_FILE, "wb") as fh:
            pickle.dump(self._chunks, fh)
        with open(self.path / self.META_FILE, "w") as fh:
            json.dump(
                {"dim": self._dim, "total": len(self._chunks), "requires_matter_id": True},
                fh,
            )
        (self.path / self.CHUNKS_VERSION_FILE).write_text(
            str(self.CHUNKS_VERSION), encoding="utf-8"
        )

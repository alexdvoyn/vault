"""Local embedding via Ollama.

Uses the Ollama /api/embeddings endpoint so that no data leaves the host.
"""
from __future__ import annotations

import os
from typing import List

import httpx

_OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
_EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
_TIMEOUT = 120.0


class Embedder:
    """Wraps the Ollama embedding endpoint."""

    def __init__(
        self,
        base_url: str = _OLLAMA_BASE,
        model: str = _EMBED_MODEL,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._client = httpx.Client(timeout=_TIMEOUT)

    def embed(self, text: str) -> List[float]:
        """Return the embedding vector for a single text string."""
        resp = self._client.post(
            f"{self.base_url}/api/embeddings",
            json={"model": self.model, "prompt": text},
        )
        resp.raise_for_status()
        return resp.json()["embedding"]

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Return embeddings for a list of texts."""
        return [self.embed(t) for t in texts]

    def close(self) -> None:
        self._client.close()

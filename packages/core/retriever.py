"""RAG retriever: embeds query, fetches context, formats citations."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .chunker import Chunk
from .embedder import Embedder
from .vectorstore import VectorStore


@dataclass
class Citation:
    file_path: str
    chunk_index: int
    page: int | None
    excerpt: str
    score: float

    def as_dict(self) -> dict:
        return {
            "file_path": self.file_path,
            "chunk_index": self.chunk_index,
            "page": self.page,
            "excerpt": self.excerpt[:300],
            "score": round(self.score, 4),
        }


@dataclass
class RetrievalResult:
    chunks: List[Chunk]
    citations: List[Citation]
    context_text: str


class Retriever:
    """Embeds a query, retrieves top-k chunks, and assembles a context block."""

    def __init__(
        self,
        store: VectorStore,
        embedder: Embedder,
        top_k: int = 5,
    ) -> None:
        self.store = store
        self.embedder = embedder
        self.top_k = top_k

    def retrieve(self, query: str, matter_id: str) -> RetrievalResult:
        """Retrieve the most relevant chunks for *query*."""
        vec = self.embedder.embed(query)
        results = self.store.search(vec, top_k=self.top_k, matter_id=matter_id)

        chunks: List[Chunk] = []
        citations: List[Citation] = []
        context_parts: List[str] = []

        for rank, (chunk, score) in enumerate(results, start=1):
            chunks.append(chunk)
            citations.append(
                Citation(
                    file_path=chunk.file_path,
                    chunk_index=chunk.chunk_index,
                    page=chunk.page,
                    excerpt=chunk.text,
                    score=score,
                )
            )
            page_info = f" (page {chunk.page})" if chunk.page else ""
            context_parts.append(
                f"[{rank}] Source: {chunk.file_path}{page_info}\n{chunk.text}"
            )

        return RetrievalResult(
            chunks=chunks,
            citations=citations,
            context_text="\n\n---\n\n".join(context_parts),
        )

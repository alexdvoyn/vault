"""Tests for matter-scoped vector store and retrieval."""
from __future__ import annotations

from packages.core.chunker import Chunk
from packages.core.retriever import Retriever
from packages.core.vectorstore import VectorStore


class DummyEmbedder:
    def embed(self, _: str) -> list[float]:
        return [0.0, 0.0]


def _chunk(file_path: str, matter_id: str, embedding: list[float], text: str) -> Chunk:
    chunk = Chunk(
        text=text,
        file_path=file_path,
        chunk_index=0,
        char_start=0,
        char_end=len(text),
        metadata={"matter_id": matter_id},
    )
    chunk.embedding = embedding
    return chunk


def test_vectorstore_search_scoped_by_matter(tmp_path):
    store = VectorStore(path=tmp_path / "vectorstore")
    c1 = _chunk("/tmp/a.txt", "M1", [0.0, 0.0], "alpha")
    c2 = _chunk("/tmp/b.txt", "M2", [0.1, 0.1], "beta")
    store.add([c1, c2])

    m1 = store.search([0.0, 0.0], top_k=5, matter_id="M1")
    m2 = store.search([0.0, 0.0], top_k=5, matter_id="M2")

    assert len(m1) == 1
    assert m1[0][0].metadata["matter_id"] == "M1"
    assert len(m2) == 1
    assert m2[0][0].metadata["matter_id"] == "M2"


def test_retriever_scoped_by_matter(tmp_path):
    store = VectorStore(path=tmp_path / "vectorstore")
    store.add([
        _chunk("/tmp/a.txt", "matter-A", [0.0, 0.0], "A text"),
        _chunk("/tmp/b.txt", "matter-B", [0.0, 0.1], "B text"),
    ])
    retriever = Retriever(store=store, embedder=DummyEmbedder(), top_k=5)

    result_a = retriever.retrieve("question", matter_id="matter-A")
    result_b = retriever.retrieve("question", matter_id="matter-B")

    assert len(result_a.chunks) == 1
    assert result_a.chunks[0].metadata["matter_id"] == "matter-A"
    assert len(result_b.chunks) == 1
    assert result_b.chunks[0].metadata["matter_id"] == "matter-B"


def test_vectorstore_search_requires_matter_id(tmp_path):
    store = VectorStore(path=tmp_path / "vectorstore")
    store.add([_chunk("/tmp/a.txt", "M1", [0.0, 0.0], "alpha")])

    assert store.search([0.0, 0.0], top_k=5, matter_id="") == []

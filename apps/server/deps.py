"""Shared singleton instances used across routers."""
from __future__ import annotations

import os
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT))

from packages.core.embedder import Embedder
from packages.core.vectorstore import VectorStore
from packages.core.retriever import Retriever

_store: VectorStore | None = None
_embedder: Embedder | None = None
_retriever: Retriever | None = None


def get_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore(os.getenv("VECTOR_STORE_PATH", "./data/vectorstore"))
    return _store


def get_embedder() -> Embedder:
    global _embedder
    if _embedder is None:
        _embedder = Embedder()
    return _embedder


def get_retriever() -> Retriever:
    global _retriever
    if _retriever is None:
        _retriever = Retriever(store=get_store(), embedder=get_embedder())
    return _retriever

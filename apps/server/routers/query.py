"""Query router: RAG-powered question answering with citations."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT))

from apps.server.deps import get_retriever
from apps.server.audit import log_event
from apps.server.matter import ensure_matter_has_indexed_docs
from apps.server.auth import require_role

router = APIRouter()

_OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
_TIMEOUT = 120.0

_SYSTEM_PROMPT = (
    "You are LemonVault, a private AI assistant. "
    "Answer questions using ONLY the provided context. "
    "Always cite your sources by referencing the [N] markers. "
    "If the context does not contain the answer, say so clearly."
)


class QueryRequest(BaseModel):
    matter_id: str
    question: str
    top_k: int = 5
    user: str = "admin"


class CitationOut(BaseModel):
    file_path: str
    chunk_index: int
    page: int | None
    excerpt: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    citations: List[CitationOut]
    model: str


def _ask_ollama(prompt: str, model: str) -> str:
    resp = httpx.post(
        f"{_OLLAMA_BASE}/api/generate",
        json={"model": model, "prompt": prompt, "stream": False},
        timeout=_TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json().get("response", "").strip()


@router.post("/", response_model=QueryResponse)
async def query(req: QueryRequest, token_payload: dict = Depends(require_role("readonly"))):
    user = token_payload.get("username", "unknown")
    retriever = get_retriever()
    ensure_matter_has_indexed_docs(retriever, req.matter_id)

    result = retriever.retrieve(req.question, matter_id=req.matter_id)

    prompt = (
        f"{_SYSTEM_PROMPT}\n\n"
        f"Context:\n{result.context_text}\n\n"
        f"Question: {req.question}\n\n"
        "Answer:"
    )

    try:
        answer = _ask_ollama(prompt, _MODEL)
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Ollama error: {exc}. Ensure Ollama is running and the model is pulled.",
        )

    log_event(
        user=user,
        action="query",
        matter_id=req.matter_id,
        files=[c.file_path for c in result.citations],
        model=_MODEL,
        extra={"question": req.question},
    )

    return QueryResponse(
        answer=answer,
        citations=[CitationOut(**c.as_dict()) for c in result.citations],
        model=_MODEL,
    )

"""Indexing router: accept a folder path and index all supported documents."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT))

from packages.core.chunker import chunk_text
from packages.core.parsers import parse_document
from apps.server.deps import get_embedder, get_store
from apps.server.audit import log_event

router = APIRouter()

SUPPORTED = {".pdf", ".docx", ".txt", ".md", ".markdown"}

# Tracks per-folder indexing progress (simple in-memory dict)
_progress: dict[str, dict] = {}


class IndexRequest(BaseModel):
    folder_path: str
    user: str = "admin"


class IndexStatus(BaseModel):
    folder: str
    status: str  # idle | running | done | error
    total: int = 0
    indexed: int = 0
    files: List[str] = []
    error: str | None = None


def _do_index(folder: str, user: str) -> None:
    """Background task: walk *folder* and index all supported files."""
    _progress[folder] = {"status": "running", "total": 0, "indexed": 0, "files": []}
    store = get_store()
    embedder = get_embedder()

    p = Path(folder)
    files = [f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in SUPPORTED]
    _progress[folder]["total"] = len(files)

    indexed_files: list[str] = []
    try:
        for f in files:
            # Remove stale chunks for this file before re-indexing
            store.clear_file(str(f))
            try:
                pages = parse_document(f)
            except Exception:
                continue

            chunks_for_file = []
            for page_num, text in pages:
                chunks_for_file.extend(
                    chunk_text(text, str(f), page=page_num)
                )

            texts = [c.text for c in chunks_for_file]
            if not texts:
                continue

            embeddings = embedder.embed_batch(texts)
            for chunk, emb in zip(chunks_for_file, embeddings):
                chunk.embedding = emb

            store.add(chunks_for_file)
            indexed_files.append(str(f))
            _progress[folder]["indexed"] += 1

        _progress[folder].update(
            {"status": "done", "files": indexed_files}
        )
        log_event(user=user, action="index_folder", files=indexed_files)
    except Exception as exc:
        _progress[folder].update({"status": "error", "error": str(exc)})


@router.post("/start", response_model=IndexStatus)
async def start_indexing(req: IndexRequest, bg: BackgroundTasks):
    folder = os.path.expanduser(req.folder_path)
    if not os.path.isdir(folder):
        raise HTTPException(status_code=400, detail=f"Not a directory: {folder}")
    if _progress.get(folder, {}).get("status") == "running":
        return IndexStatus(folder=folder, status="running", **_progress[folder])
    bg.add_task(_do_index, folder, req.user)
    _progress[folder] = {"status": "running", "total": 0, "indexed": 0, "files": []}
    return IndexStatus(folder=folder, status="running")


@router.get("/status", response_model=IndexStatus)
async def get_status(folder_path: str):
    folder = os.path.expanduser(folder_path)
    if folder not in _progress:
        return IndexStatus(folder=folder, status="idle")
    p = _progress[folder]
    return IndexStatus(
        folder=folder,
        status=p.get("status", "idle"),
        total=p.get("total", 0),
        indexed=p.get("indexed", 0),
        files=p.get("files", []),
        error=p.get("error"),
    )


@router.get("/files", response_model=List[str])
async def list_indexed_files():
    return get_store().list_files()

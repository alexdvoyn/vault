"""Indexing router: accept a folder path and index all supported documents."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT))

from packages.core.chunker import chunk_text
from packages.core.parsers import parse_document
from apps.server.deps import get_embedder, get_store
from apps.server.audit import log_event
from apps.server.auth import require_role

router = APIRouter()

SUPPORTED = {".pdf", ".docx", ".txt", ".md", ".markdown"}

# Tracks per-folder indexing progress (simple in-memory dict)
_progress: dict[tuple[str, str], dict] = {}


class IndexRequest(BaseModel):
    matter_id: str
    folder_path: str
    user: str = "admin"


class IndexStatus(BaseModel):
    folder: str
    status: str  # idle | running | done | error
    total: int = 0
    indexed: int = 0
    files: List[str] = []
    error: str | None = None


class IndexStatusRequest(BaseModel):
    matter_id: str
    folder_path: str


def _progress_key(matter_id: str, folder: str) -> tuple[str, str]:
    return (matter_id, folder)


def _do_index(folder: str, matter_id: str, user: str) -> None:
    """Background task: walk *folder* and index all supported files."""
    key = _progress_key(matter_id, folder)
    _progress[key] = {"status": "running", "total": 0, "indexed": 0, "files": []}
    store = get_store()
    embedder = get_embedder()

    p = Path(folder)
    files = [f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in SUPPORTED]
    _progress[key]["total"] = len(files)

    indexed_files: list[str] = []
    try:
        for f in files:
            # Remove stale chunks for this file before re-indexing
            store.clear_file(str(f), matter_id=matter_id)
            try:
                pages = parse_document(f)
            except Exception:
                continue

            chunks_for_file = []
            for page_num, text in pages:
                chunks_for_file.extend(
                    chunk_text(text, str(f), page=page_num)
                )
            for chunk in chunks_for_file:
                chunk.metadata["matter_id"] = matter_id

            texts = [c.text for c in chunks_for_file]
            if not texts:
                continue

            embeddings = embedder.embed_batch(texts)
            for chunk, emb in zip(chunks_for_file, embeddings):
                chunk.embedding = emb

            store.add(chunks_for_file)
            indexed_files.append(str(f))
            _progress[key]["indexed"] += 1

        _progress[key].update(
            {"status": "done", "files": indexed_files}
        )
        log_event(
            user=user,
            action="index_folder",
            matter_id=matter_id,
            files=indexed_files,
        )
    except Exception as exc:
        _progress[key].update({"status": "error", "error": str(exc)})


@router.post("/start", response_model=IndexStatus)
async def start_indexing(req: IndexRequest, bg: BackgroundTasks, token_payload: dict = Depends(require_role("admin"))):
    user = token_payload.get("username", "unknown")
    folder = os.path.expanduser(req.folder_path)
    key = _progress_key(req.matter_id, folder)
    if not os.path.isdir(folder):
        raise HTTPException(status_code=400, detail=f"Not a directory: {folder}")
    if _progress.get(key, {}).get("status") == "running":
        return IndexStatus(folder=folder, status="running", **_progress[key])
    bg.add_task(_do_index, folder, req.matter_id, user)
    _progress[key] = {"status": "running", "total": 0, "indexed": 0, "files": []}
    return IndexStatus(folder=folder, status="running")


def _status_for(matter_id: str, folder_path: str) -> IndexStatus:
    folder = os.path.expanduser(folder_path)
    key = _progress_key(matter_id, folder)
    if key not in _progress:
        return IndexStatus(folder=folder, status="idle")
    p = _progress[key]
    return IndexStatus(
        folder=folder,
        status=p.get("status", "idle"),
        total=p.get("total", 0),
        indexed=p.get("indexed", 0),
        files=p.get("files", []),
        error=p.get("error"),
    )


@router.get("/status", response_model=IndexStatus)
async def get_status(folder_path: str, matter_id: str):
    return _status_for(matter_id, folder_path)


@router.post("/status", response_model=IndexStatus)
async def get_status_post(req: IndexStatusRequest):
    return _status_for(req.matter_id, req.folder_path)


@router.get("/files", response_model=List[str])
async def list_indexed_files(matter_id: str):
    return get_store().list_files_by_matter(matter_id)

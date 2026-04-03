"""Matter-scoping helpers for API routers."""
from __future__ import annotations

from fastapi import HTTPException

from packages.core.retriever import Retriever


def ensure_matter_has_indexed_docs(retriever: Retriever, matter_id: str) -> None:
    """Raise if no indexed documents exist for the requested matter."""
    if not retriever.store.list_files_by_matter(matter_id):
        raise HTTPException(
            status_code=400,
            detail="No documents indexed for this matter yet. Please index a folder first.",
        )

"""Vault Node – FastAPI application entry point."""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Ensure the repo root is importable (packages/core, etc.)
_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT))

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .routers import index as index_router
from .routers import query as query_router
from .routers import workflows as wf_router
from .routers import audit as audit_router

app = FastAPI(
    title="Vault Node API",
    version="0.1.0",
    description="Local RAG + workflow engine for regulated industries.",
)

# Allow the Vite dev server (localhost:5173) to reach the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(index_router.router, prefix="/api/index", tags=["Indexing"])
app.include_router(query_router.router, prefix="/api/query", tags=["Query"])
app.include_router(wf_router.router, prefix="/api/workflows", tags=["Workflows"])
app.include_router(audit_router.router, prefix="/api/audit", tags=["Audit"])


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok", "version": "0.1.0"}

"""LemonVault – FastAPI application entry point."""
from __future__ import annotations

import sys
from pathlib import Path

# Ensure the repo root is importable (packages/core, etc.)
_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT))

from dotenv import load_dotenv

load_dotenv()

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .auth import require_role, router as auth_router, verify_token
from .routers import index as index_router
from .routers import query as query_router
from .routers import workflows as wf_router
from .routers import audit as audit_router
from .routers import evidence as evidence_router  # noqa: E402
from .routers import controls as controls_router
from .routers import posture as posture_router

app = FastAPI(
    title="LemonVault API",
    version="0.1.0",
    description="Local RAG + workflow engine for regulated industries.",
)

# Allow the Vite dev server (localhost:5173) to reach the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/auth", tags=["Auth"])
app.include_router(
    index_router.router,
    prefix="/api/index",
    tags=["Indexing"],
    dependencies=[Depends(require_role("admin"))],
)
app.include_router(
    query_router.router,
    prefix="/api/query",
    tags=["Query"],
    dependencies=[Depends(require_role("readonly"))],
)
app.include_router(
    wf_router.router,
    prefix="/api/workflows",
    tags=["Workflows"],
    dependencies=[Depends(require_role("user", "admin"))],
)
app.include_router(
    evidence_router.router,
    prefix="/api/evidence",
    tags=["Evidence"],
    dependencies=[Depends(require_role("user", "admin"))],
)
app.include_router(
    controls_router.router,
    prefix="/api/controls",
    tags=["Controls"],
    dependencies=[Depends(require_role("readonly"))],
)
app.include_router(
    audit_router.router,
    prefix="/api/audit",
    tags=["Audit"],
    dependencies=[Depends(require_role("admin"))],
)
app.include_router(
    posture_router.router,
    prefix="/api/posture",
    tags=["Posture"],
    dependencies=[Depends(require_role("readonly"))],
)


@app.get("/api/health")
async def health(token_payload: dict[str, str] = Depends(verify_token)) -> dict:
    return {"status": "ok", "version": "0.1.0"}

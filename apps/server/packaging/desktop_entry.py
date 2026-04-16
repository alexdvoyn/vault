"""Desktop entry point for bundled LemonVault backend."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import uvicorn

def _find_repo_root(start: Path) -> Path:
    for parent in start.parents:
        if (parent / "apps").is_dir() and (parent / "packages").is_dir():
            return parent
    raise RuntimeError("Could not locate repository root for LemonVault desktop backend.")


_ROOT = _find_repo_root(Path(__file__).resolve())
sys.path.insert(0, str(_ROOT))
os.chdir(_ROOT)

from apps.server.main import app  # noqa: E402


def main() -> None:
    host = os.getenv("BIND_HOST", "127.0.0.1")
    port = int(os.getenv("BIND_PORT", "8000"))
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    main()

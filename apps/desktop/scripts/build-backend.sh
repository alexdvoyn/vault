#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
PYTHON_BIN="$ROOT_DIR/.venv/bin/python"

if [[ ! -x "$PYTHON_BIN" ]]; then
  echo "Missing virtualenv at $ROOT_DIR/.venv"
  echo "Run: cd $ROOT_DIR && make setup"
  exit 1
fi

echo "→ Installing PyInstaller in local virtualenv ..."
"$PYTHON_BIN" -m pip install pyinstaller

echo "→ Building bundled backend executable ..."
"$PYTHON_BIN" -m PyInstaller \
  --noconfirm \
  --clean \
  --name lemonvault-backend \
  --distpath "$ROOT_DIR/apps/server/dist" \
  --workpath "$ROOT_DIR/apps/server/build/pyinstaller" \
  --specpath "$ROOT_DIR/apps/server/build/pyinstaller" \
  --paths "$ROOT_DIR" \
  "$ROOT_DIR/apps/server/packaging/desktop_entry.py"

echo "✓ Backend bundle created at $ROOT_DIR/apps/server/dist/lemonvault-backend"

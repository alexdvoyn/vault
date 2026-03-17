#!/usr/bin/env bash
# Vault Node – development start script
# Usage: ./scripts/dev.sh
#
# Starts the FastAPI backend and Vite frontend in parallel.
# Press Ctrl-C to stop both.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

if [ ! -d .venv ]; then
  echo "✗ Virtual environment not found. Run: make setup  or: ./scripts/setup.sh"
  exit 1
fi

# Load .env if present
if [ -f .env ]; then
  # shellcheck disable=SC1091
  set -a; source .env; set +a
fi

BIND_HOST="${BIND_HOST:-127.0.0.1}"
BIND_PORT="${BIND_PORT:-8000}"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Vault Node – Development"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Backend  →  http://${BIND_HOST}:${BIND_PORT}"
echo "  Frontend →  http://localhost:5173"
echo "  API docs →  http://${BIND_HOST}:${BIND_PORT}/docs"
echo ""
echo "  Press Ctrl-C to stop."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Kill child processes on exit
trap 'kill 0' SIGINT SIGTERM EXIT

# Start FastAPI
PYTHONPATH="$REPO_ROOT" .venv/bin/uvicorn apps.server.main:app \
  --host "$BIND_HOST" \
  --port "$BIND_PORT" \
  --reload \
  --reload-dir "$REPO_ROOT/apps/server" \
  --reload-dir "$REPO_ROOT/packages/core" &

# Start Vite
cd apps/web && npm run dev &

wait

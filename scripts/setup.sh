#!/usr/bin/env bash
# LemonVault – first-time setup script
# Usage: ./scripts/setup.sh

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  LemonVault – Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# ── Python virtualenv ──────────────────────────────────────────────────────────
echo "→ Creating Python virtual environment…"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip --quiet

echo "→ Installing Python dependencies…"
.venv/bin/pip install -r apps/server/requirements.txt --quiet
.venv/bin/pip install -r packages/core/requirements.txt --quiet

# ── Node dependencies ──────────────────────────────────────────────────────────
echo "→ Installing Node.js dependencies…"
cd apps/web && npm install --silent && cd "$REPO_ROOT"

# ── Data directory ─────────────────────────────────────────────────────────────
echo "→ Creating data directory…"
mkdir -p data

# ── .env ──────────────────────────────────────────────────────────────────────
if [ ! -f .env ]; then
  echo "→ Creating .env from .env.example…"
  cp .env.example .env
else
  echo "→ .env already exists; skipping."
fi

echo ""
echo "✓ Setup complete!"
echo ""
echo "  Next steps:"
echo "  1. Ensure Ollama is running:  ollama serve"
echo "  2. Pull models:               ollama pull llama3 && ollama pull nomic-embed-text"
echo "  3. Start LemonVault:          ./scripts/dev.sh  (or: make dev)"

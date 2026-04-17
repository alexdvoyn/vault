.PHONY: setup dev landing desktop desktop-dist test lint clean

PYTHON := python3
VENV   := .venv
PIP    := $(VENV)/bin/pip
UVICORN := $(VENV)/bin/uvicorn

# ── First-time setup ──────────────────────────────────────────────────────────
setup:
	@echo "→ Creating Python virtual environment …"
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r apps/server/requirements.txt -c requirements.lock
	$(PIP) install -r packages/core/requirements.txt -c requirements.lock
	$(PIP) install -r requirements-dev.txt -c requirements.lock
	@echo "→ Installing frontend dependencies …"
	cd apps/web && npm install
	@echo "→ Creating data directory …"
	mkdir -p data
	cp -n .env.example .env || true
	@echo "✓ Setup complete. Run 'make dev' to start."

# ── Development (backend + frontend) ─────────────────────────────────────────
dev:
	@echo "→ Starting LemonVault …"
	@echo "   Backend  → http://localhost:8000"
	@echo "   Frontend → http://localhost:5173"
	@trap 'kill 0' SIGINT; \
	  $(UVICORN) apps.server.main:app --host $${BIND_HOST:-127.0.0.1} --port $${BIND_PORT:-8000} --reload & \
	  cd apps/web && npm run dev & \
	  wait

# ── Landing page local preview ────────────────────────────────────────────────
landing:
	@echo "→ Serving landing page on http://localhost:3000"
	$(PYTHON) -m http.server 3000 --directory apps/landing

# ── Desktop app (Electron wrapper) ────────────────────────────────────────────
desktop:
	@echo "→ Building backend + frontend for desktop and launching Electron"
	cd apps/desktop && npm install
	cd apps/desktop && npm run build
	cd apps/desktop && npm run start

desktop-dist:
	@echo "→ Building macOS DMG via Electron Builder"
	cd apps/desktop && npm install
	cd apps/desktop && npm run dist

# ── Tests ─────────────────────────────────────────────────────────────────────
test:
	$(VENV)/bin/pytest packages/core/tests/ apps/server/tests/ -v

# ── Lint ──────────────────────────────────────────────────────────────────────
lint:
	$(VENV)/bin/ruff check packages/ apps/server/
	$(VENV)/bin/ruff format --check packages/ apps/server/

# ── Clean ─────────────────────────────────────────────────────────────────────
clean:
	rm -rf $(VENV) apps/web/node_modules apps/web/dist data/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

# LemonVault – Continuous Compliance Posture Intelligence

> On-premises AI compliance platform for regulated industries.  
> Continuous posture scoring · drift detection · evidence generation · all local.

---

## What is LemonVault?

LemonVault is the first on-premises AI platform that gives regulated businesses a **continuous, evidence-verified compliance posture score** — so they always know where they stand, not just when auditors show up.

### Core Capabilities

- **PostureIQ™** — Continuous AI-driven compliance posture scoring across every control
- **DriftGuard™** — Real-time control drift detection and alerting
- **EvidenceChain™** — Tamper-evident, SHA-256 chained evidence trail
- **Evidence Packs** — Audit-ready evidence generation with source-level citations
- **Zero cloud exposure** — All processing happens locally with local LLMs

---

## Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| Python | ≥ 3.11 | [python.org](https://www.python.org/) |
| Node.js | ≥ 18 | [nodejs.org](https://nodejs.org/) |
| Ollama | latest | `brew install ollama` or [ollama.ai](https://ollama.ai) |

### Optional OCR dependencies (for scanned PDFs)

If you want OCR fallback for scanned PDFs, install system tools first:

```bash
brew install tesseract poppler
```

### Pull a local model (required before first run)

```bash
ollama pull llama3          # default; ~4 GB
# or any compatible model, e.g.:
ollama pull mistral
ollama pull phi3
# Pull embedding model:
ollama pull nomic-embed-text
```

---

## One-command run

```bash
# First-time setup (creates virtualenv, installs deps)
make setup

# Start everything (backend + frontend dev server)
make dev
```

Then open:
- **Demo UI** → http://localhost:5173
- **API docs** → http://localhost:8000/docs

The demo UI now auto-requests a local dev token when `DEV_MODE=true` (default).
If you disable `DEV_MODE`, use your normal production authentication flow and provide
a valid bearer token before using demo actions.

---

## Stage 1: Open demo like an app on your own Mac

1. Start the project:

   ```bash
   cd <project-root>
   make setup
   make dev
   ```

2. Open `http://localhost:5173` in Chrome or Edge.
3. Install it as an app:
   - **Chrome**: *More tools → Create shortcut… → Open as window*
   - **Edge**: *Apps → Install this site as an app*

This gives you a dock/applications launcher experience for local demo use.

---

## Stage 2: Build a downloadable macOS app (.dmg)

Use this when you want to distribute LemonVault as installable software.

### Build locally

```bash
cd <project-root>
make setup
make desktop-dist
```

What this does:
- Builds frontend production assets (`apps/web/dist`)
- Bundles backend into a standalone executable with PyInstaller (`apps/server/dist/lemonvault-backend`)
- Wraps both inside Electron and creates a macOS DMG (`apps/desktop/dist`)

### Run desktop app locally (without DMG)

```bash
cd <project-root>
make desktop
```

### Code signing for macOS distribution

`electron-builder` supports signing/notarization when Apple credentials are available
in environment variables. For unsigned local testing, `make desktop-dist` is enough.

### Publish as downloadable software

1. Build DMG via `make desktop-dist`
2. Create a GitHub Release
3. Upload `apps/desktop/dist/LemonVault-<version>.dmg` as a release asset

---

## Landing page (local preview)

```bash
# Static preview — just open the file:
open apps/landing/index.html

# Or serve with a simple Python server:
make landing
# then open http://localhost:3000
```

---

## Deploy landing page to GitHub Pages

1. Push to the `main` branch — the GitHub Actions workflow  
   (`.github/workflows/pages.yml`) automatically builds and deploys.
2. In your repo's **Settings → Pages**, set *Source* to  
   **GitHub Actions**.
3. The live URL will be `https://<user>.github.io/<repo>/`.

---

## CI pipeline

This repository now has an application CI workflow at `.github/workflows/ci.yml` that runs on push and pull requests:
- Backend lint (`make lint`)
- Backend tests (`make test`)
- Frontend build (`npm run build` in `apps/web`)

---

## Configuration

Copy `.env.example` to `.env` and adjust as needed:

```bash
cp .env.example .env
```

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API endpoint |
| `OLLAMA_MODEL` | `llama3` | Model name for LLM calls |
| `EMBED_MODEL` | `nomic-embed-text` | Embedding model (must be pulled) |
| `VECTOR_STORE_PATH` | `./data/vectorstore` | Path for persistent vector index |
| `AUDIT_LOG_PATH` | `./data/audit.log` | Append-only audit log path |
| `CHUNK_SIZE` | `512` | Tokens per chunk |
| `CHUNK_OVERLAP` | `64` | Token overlap between chunks |
| `BIND_HOST` | `127.0.0.1` | Bind address (use `0.0.0.0` for LAN – see warning below) |
| `BIND_PORT` | `8000` | Backend port |
| `JWT_SECRET` | `replace-with-a-long-random-secret` | HMAC secret used to sign/verify JWT bearer tokens (required in production) |
| `TOKEN_EXPIRE_HOURS` | `24` | Token lifetime in hours |
| `DEV_MODE` | `true` | Enables `/api/auth/dev-token` for local development only |
| `DEV_TOKEN_RATE_LIMIT` | `60` | Max `/api/auth/dev-token` requests per client per window |
| `DEV_TOKEN_RATE_WINDOW_SECONDS` | `60` | Rate-limit window in seconds for dev token endpoint |
| `CORS_ALLOW_ORIGINS` | `http://localhost:5173,...` | Comma-separated allowed origins |
| `CORS_ALLOW_METHODS` | `GET,POST,PUT,PATCH,DELETE,OPTIONS` | Comma-separated allowed methods |
| `CORS_ALLOW_HEADERS` | `Authorization,Content-Type` | Comma-separated allowed headers |
| `ENABLE_OCR` | `false` | Enable OCR fallback for PDFs when extracted text is empty/near-empty |
| `OCR_DPI` | `300` | DPI for PDF page rendering used by OCR fallback |
| `OCR_LANG` | `eng` | Tesseract OCR language(s), e.g. `eng` or `eng+deu` |
| `POSTURE_STORE_PATH` | `./data/posture` | Directory for posture snapshot persistence |

> **LAN Warning**: Setting `BIND_HOST=0.0.0.0` exposes the API on your  
> local network. Ensure your firewall rules are appropriate and consider  
> enabling authentication before doing so in sensitive environments.

---

## API auth (JWT + RBAC)

All `/api/*` endpoints require a bearer token.

For local development (`DEV_MODE=true`), generate a token from the dev endpoint (rate-limited and intended for local-only use):

```bash
curl -X POST http://localhost:8000/api/auth/dev-token \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","role":"admin"}'
```

Use the returned `access_token`:

```bash
TOKEN="<paste token>"
curl http://localhost:8000/api/health \
  -H "Authorization: Bearer $TOKEN"
```

Role policy:
- `admin`: indexing + audit + workflows + query
- `user`: workflows + query
- `readonly`: query only

Current auth scope:
- JWT bearer authentication + RBAC is implemented.
- `/api/auth/dev-token` is for local development only and is disabled when `DEV_MODE=false`.
- Production deployments should replace the dev-token flow with enterprise IdP integration (OIDC/SAML/SSO), credential storage, and token lifecycle controls.

---

## Audit integrity

Audit events are written to `AUDIT_LOG_PATH` as append-only JSONL with:
- RFC3339 UTC timestamp (`timestamp`)
- `user`, `action`, optional `model`, `files`, `extra`, and `app_version`
- tamper-evident chain fields: `prev_hash` and `hash` (SHA-256 over the canonical entry payload)

Writes are protected with a single-host file lock to avoid concurrent write corruption.

Admins can verify chain integrity:

```bash
curl http://localhost:8000/api/audit/verify \
  -H "Authorization: Bearer $TOKEN"
```

Response:
- `{"status":"ok","first_bad_line":null}` when valid
- `{"status":"failed","first_bad_line":<line_number>}` when corruption/tampering is detected

---

## Continuous Compliance Posture Engine

The Posture Engine continuously assesses your compliance posture against
indexed documents, producing per-control scores, findings, gaps, and
drift alerts.

### Posture assessment

Run a full posture assessment for a matter against a compliance framework:

```bash
curl -X POST http://localhost:8000/api/posture/assess \
  -H "Authorization: ******" \
  -H "Content-Type: application/json" \
  -d '{"matter_id":"matter-1","framework_id":"dora-2025"}'
```

Response includes:
- `overall_score` (0.0 – 1.0) and `overall_status`
- Per-control `control_scores[]` with `status`, `score`, `finding`, `gaps`, `recommendations`
- `drift_alerts[]` showing changes from the previous snapshot
- `snapshot_id` for future reference

### Posture history

Track posture over time:

```bash
curl "http://localhost:8000/api/posture/history?matter_id=matter-1&framework_id=dora-2025" \
  -H "Authorization: ******"
```

### Drift detection

Compare two snapshots to see what changed:

```bash
curl -X POST http://localhost:8000/api/posture/drift \
  -H "Authorization: ******" \
  -H "Content-Type: application/json" \
  -d '{"matter_id":"matter-1","framework_id":"dora-2025"}'
```

Drift types: `score_decrease`, `evidence_expired`, `new_gap`, `status_degraded`.

### Posture dashboard

Get a multi-framework posture overview with trend data:

```bash
curl "http://localhost:8000/api/posture/dashboard?matter_id=matter-1" \
  -H "Authorization: ******"
```

### Evidence freshness rules

Configure how long different evidence types remain valid:

```bash
# Add a rule
curl -X POST http://localhost:8000/api/posture/freshness-rules \
  -H "Authorization: ******" \
  -H "Content-Type: application/json" \
  -d '{"evidence_type":"penetration_test","max_age_days":365,"framework_id":"*"}'

# List all rules
curl http://localhost:8000/api/posture/freshness-rules \
  -H "Authorization: ******"
```

### Posture report export

Export a posture snapshot as a Markdown report:

```bash
curl -X POST http://localhost:8000/api/posture/report \
  -H "Authorization: ******" \
  -H "Content-Type: application/json" \
  -d '{"matter_id":"matter-1","snapshot_id":"<snapshot-id>"}'
```

### Posture configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTURE_STORE_PATH` | `./data/posture` | Directory for posture snapshot storage |

---

## Repo structure

```
.
├── apps/
│   ├── landing/          # Static marketing site (GitHub Pages)
│   ├── server/           # FastAPI backend
│   │   └── routers/
│   │       ├── posture.py    # Posture engine API
│   │       ├── evidence.py   # Evidence pack generation
│   │       ├── controls.py   # Compliance frameworks
│   │       ├── query.py      # RAG query
│   │       ├── index.py      # Document indexing
│   │       ├── workflows.py  # Summarization & reports
│   │       └── audit.py      # Audit log
│   └── web/              # Demo app frontend (Vite + vanilla JS)
├── packages/
│   └── core/             # RAG engine, parsers, vector store, posture models
│       ├── posture.py        # PostureScore, PostureSnapshot, DriftAlert, PostureStore
│       ├── posture_engine.py # Assessment engine, drift detection, report rendering
│       ├── controls.py       # Control framework data structures
│       ├── frameworks/       # DORA, AML/CDD framework definitions
│       ├── retriever.py      # RAG retriever with citations
│       ├── vectorstore.py    # FAISS vector store
│       ├── chunker.py        # Text chunking
│       └── parsers.py        # Document parsing (PDF, DOCX, TXT, MD)
├── data/                 # Local artifacts (gitignored)
├── scripts/              # Helper scripts
├── .env.example
└── Makefile
```

---

## Limitations & next steps

- Embeddings require `nomic-embed-text` via Ollama (`ollama pull nomic-embed-text`).  
  Alternatively set `EMBED_MODEL` to another locally-pulled model.
- PDF page-number extraction works for text-based PDFs; optional OCR fallback is available for scanned PDFs (requires extra system dependencies).
- DOCX table parsing extracts cell text but does not preserve formatting.
- Current auth is JWT + RBAC with a development token endpoint; production hardening still needed (IdP integration, refresh/revocation, and centralized identity management).
- Vector store is FAISS (in-process, single-node); replace with ChromaDB or pgvector for multi-node.
- Audit logs are append-only flat JSON lines; route to a SIEM for production use.

---

## Versioning & release notes

- Application version is tracked in the root `VERSION` file.
- `CHANGELOG.md` tracks release notes.
- The project follows semantic versioning for release increments.

---

## Containerized deployment (baseline)

Run API + web preview with Docker Compose:

```bash
export JWT_SECRET="<long-random-secret>"
docker compose up --build
```

- API: http://localhost:8000
- Web: http://localhost:5173

For production, set `DEV_MODE=false`, configure strict `CORS_ALLOW_ORIGINS`, and provide persistent storage/backup for `./data`.

---

## Desktop installer prerequisites (important)

The desktop app still depends on local Ollama models.

After users install LemonVault:

1. Install Ollama (`brew install ollama` or official installer)
2. Pull required models:

   ```bash
   ollama pull llama3
   ollama pull nomic-embed-text
   ```

3. Launch LemonVault app

# LemonVault – Private AI for Compliance Evidence Generation

> On-premises AI knowledge platform for regulated industries.  
> All processing happens locally — no cloud, no data leakage.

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
If you disable `DEV_MODE`, generate a bearer token manually via `/api/auth/dev-token`
or your own auth flow before using demo actions.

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
| `JWT_SECRET` | `change-me-in-prod` | HMAC secret used to sign/verify JWT bearer tokens |
| `TOKEN_EXPIRE_HOURS` | `24` | Token lifetime in hours |
| `DEV_MODE` | `true` | Enables `/api/auth/dev-token` for local development only |
| `ENABLE_OCR` | `false` | Enable OCR fallback for PDFs when extracted text is empty/near-empty |
| `OCR_DPI` | `300` | DPI for PDF page rendering used by OCR fallback |
| `OCR_LANG` | `eng` | Tesseract OCR language(s), e.g. `eng` or `eng+deu` |

> **LAN Warning**: Setting `BIND_HOST=0.0.0.0` exposes the API on your  
> local network. Ensure your firewall rules are appropriate and consider  
> enabling authentication before doing so in sensitive environments.

---

## API auth (JWT + RBAC)

All `/api/*` endpoints require a bearer token.

For local development (`DEV_MODE=true`), generate a token:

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

## Repo structure

```
.
├── apps/
│   ├── landing/          # Static marketing site (GitHub Pages)
│   ├── server/           # FastAPI backend
│   └── web/              # Demo app frontend (Vite + vanilla JS)
├── packages/
│   └── core/             # RAG engine, parsers, vector store, chunker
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
- No authentication layer in MVP; add an API key / SSO layer before LAN deployment.
- Vector store is FAISS (in-process, single-node); replace with ChromaDB or pgvector for multi-node.
- Audit logs are append-only flat JSON lines; route to a SIEM for production use.

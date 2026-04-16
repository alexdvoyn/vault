/**
 * LemonVault – Demo App
 * Handles: indexing, chat/RAG queries, workflows, audit log UI.
 */

function resolveApiBase() {
  const injectedApiBase = window?.lemonVaultDesktop?.apiBase;
  if (injectedApiBase) {
    return injectedApiBase.replace(/\/+$/, '');
  }
  if (window.location.protocol === 'file:') {
    return 'http://127.0.0.1:8000';
  }
  return '';
}

const API = `${resolveApiBase()}/api`;
const DEV_TOKEN_STORAGE_KEY = 'vault_demo_token';
let authToken = null;
let authInitPromise = null;

// ── DOM refs ──────────────────────────────────────────────────────────────────
const folderInput      = document.getElementById('folderInput');
const matterInput      = document.getElementById('matterInput');
const btnIndex         = document.getElementById('btnIndex');
const indexProgress    = document.getElementById('indexProgress');
const progressFill     = document.getElementById('progressFill');
const progressLabel    = document.getElementById('progressLabel');
const fileList         = document.getElementById('fileList');
const chatMessages     = document.getElementById('chatMessages');
const chatForm         = document.getElementById('chatForm');
const chatInput        = document.getElementById('chatInput');
const statusBadge      = document.getElementById('statusBadge');
const btnExportLog     = document.getElementById('btnExportLog');
const summariseInput   = document.getElementById('summariseInput');
const btnSummarise     = document.getElementById('btnSummarise');
const btnWeeklyReport  = document.getElementById('btnWeeklyReport');
const workflowResult   = document.getElementById('workflowResult');
const auditList        = document.getElementById('auditList');
const frameworkSelect  = document.getElementById('frameworkSelect');

let selectedFrameworkId = '';

// ── Helpers ───────────────────────────────────────────────────────────────────

function setStatus(label, cls) {
  statusBadge.textContent = `● ${label}`;
  statusBadge.className = `badge badge-${cls}`;
}

function rememberToken(token) {
  authToken = token || null;
  if (authToken) {
    localStorage.setItem(DEV_TOKEN_STORAGE_KEY, authToken);
  } else {
    localStorage.removeItem(DEV_TOKEN_STORAGE_KEY);
  }
}

function getRequestHeaders(opts = {}) {
  const headers = { ...(opts.headers || {}) };
  const method = String(opts.method || 'GET').toUpperCase();
  if (!headers['Content-Type'] && method !== 'GET' && method !== 'HEAD') {
    headers['Content-Type'] = 'application/json';
  }
  if (authToken) {
    headers.Authorization = `Bearer ${authToken}`;
  }
  return headers;
}

function isLocalDemoHost() {
  const host = window.location.hostname;
  return host === 'localhost' || host === '127.0.0.1';
}

async function ensureAuthToken() {
  if (authToken) return authToken;
  if (!isLocalDemoHost()) {
    rememberToken(null);
    return null;
  }
  const stored = localStorage.getItem(DEV_TOKEN_STORAGE_KEY);
  if (stored) {
    rememberToken(stored);
    return authToken;
  }
  if (authInitPromise) return authInitPromise;

  authInitPromise = (async () => {
    const res = await fetch(API + '/auth/dev-token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username: 'demo-user', role: 'admin' }),
    }).catch(() => null);
    if (!res || !res.ok) return null;

    const payload = await res.json().catch(() => null);
    const token = payload?.access_token;
    if (token) rememberToken(token);
    return authToken;
  })().finally(() => {
    authInitPromise = null;
  });

  return authInitPromise;
}

async function apiFetch(path, opts = {}) {
  await ensureAuthToken();
  let res = await fetch(API + path, {
    ...opts,
    headers: getRequestHeaders(opts),
  });

  if (res.status === 401 && authToken) {
    rememberToken(null);
    await ensureAuthToken();
    res = await fetch(API + path, {
      ...opts,
      headers: getRequestHeaders(opts),
    });
  }

  if (!res.ok) {
    const contentType = (res.headers.get('content-type') || '').toLowerCase();
    if (contentType.includes('application/json')) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || res.statusText);
    }
    const detail = await res.text().catch(() => '');
    throw new Error(detail || res.statusText);
  }
  return res.json();
}

// ── Indexing ──────────────────────────────────────────────────────────────────

let pollTimer = null;

function getMatterId() {
  return (matterInput?.value || '').trim();
}

btnIndex.addEventListener('click', async () => {
  const folder = folderInput.value.trim();
  const matterId = getMatterId();
  if (!folder || !matterId) {
    alert('Enter both matter ID and folder path.');
    return;
  }

  btnIndex.disabled = true;
  setStatus('Indexing…', 'running');
  indexProgress.classList.remove('hidden');

  try {
    await apiFetch('/index/start', {
      method: 'POST',
      body: JSON.stringify({ matter_id: matterId, folder_path: folder }),
    });
    pollIndexStatus(folder, matterId);
  } catch (e) {
    alert(`Index error: ${e.message}`);
    btnIndex.disabled = false;
    setStatus('Error', 'error');
  }
});

function pollIndexStatus(folder, matterId) {
  clearInterval(pollTimer);
  pollTimer = setInterval(async () => {
    try {
      const s = await apiFetch(
        `/index/status?folder_path=${encodeURIComponent(folder)}&matter_id=${encodeURIComponent(matterId)}`
      );
      const pct = s.total > 0 ? Math.round((s.indexed / s.total) * 100) : 0;
      progressFill.style.width = `${pct}%`;
      progressLabel.textContent = `${s.indexed} / ${s.total}`;

      if (s.status === 'done' || s.status === 'error') {
        clearInterval(pollTimer);
        btnIndex.disabled = false;
        if (s.status === 'done') {
          setStatus('Ready', 'done');
          await refreshFileList();
        } else {
          setStatus('Error', 'error');
          alert(`Indexing error: ${s.error}`);
        }
      }
    } catch {
      clearInterval(pollTimer);
      btnIndex.disabled = false;
    }
  }, 1200);
}

async function refreshFileList() {
  const matterId = getMatterId();
  if (!matterId) {
    fileList.innerHTML = '<li class="file-list-empty">Enter a matter ID to view files.</li>';
    return;
  }
  try {
    const files = await apiFetch(`/index/files?matter_id=${encodeURIComponent(matterId)}`);
    fileList.innerHTML = '';
    if (!files.length) {
      fileList.innerHTML = '<li class="file-list-empty"><div class="empty-state"><div class="empty-state-icon">📁</div><div class="empty-state-text">No files indexed yet.<br>Enter a matter ID and folder path above, then click <strong>Index Folder</strong>.</div><div class="empty-state-arrow">↑</div></div></li>';
      return;
    }
    files.forEach(f => {
      const li = document.createElement('li');
      li.textContent = f.split('/').pop();
      li.title = f;
      li.classList.add('active');
      li.addEventListener('click', () => {
        summariseInput.value = f;
      });
      fileList.appendChild(li);
    });
  } catch { /* ignore */ }
}

// Load file list on startup
refreshFileList();
matterInput?.addEventListener('change', refreshFileList);
matterInput?.addEventListener('blur', refreshFileList);

// ── Chat ──────────────────────────────────────────────────────────────────────

chatForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const q = chatInput.value.trim();
  const matterId = getMatterId();
  if (!q) return;
  if (!matterId) {
    alert('Enter a matter ID first.');
    return;
  }

  addUserMessage(q);
  chatInput.value = '';

  const thinkingEl = addThinking();

  try {
    const res = await apiFetch('/query/', {
      method: 'POST',
      body: JSON.stringify({ matter_id: matterId, question: q }),
    });
    thinkingEl.remove();
    addAssistantMessage(res.answer, res.citations);
    await refreshAuditLog();
  } catch (e) {
    thinkingEl.remove();
    addAssistantMessage(`⚠ Error: ${e.message}`, []);
  }
});

function addUserMessage(text) {
  const el = document.createElement('div');
  el.className = 'message message-user';
  el.innerHTML = `<div class="bubble">${escapeHtml(text)}</div>`;
  chatMessages.appendChild(el);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addThinking() {
  const el = document.createElement('div');
  el.className = 'message message-assistant';
  el.innerHTML = `<div class="thinking"><div class="dot"></div><div class="dot"></div><div class="dot"></div></div>`
    + `<div class="skeleton" style="padding:12px 14px;margin-top:6px;">`
    + `<div class="skeleton-line skeleton"></div>`
    + `<div class="skeleton-line skeleton"></div>`
    + `<div class="skeleton-line skeleton"></div>`
    + `</div>`;
  chatMessages.appendChild(el);
  chatMessages.scrollTop = chatMessages.scrollHeight;
  return el;
}

function addAssistantMessage(text, citations = []) {
  const el = document.createElement('div');
  el.className = 'message message-assistant';

  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;
  el.appendChild(bubble);

  if (citations.length) {
    const chips = document.createElement('div');
    chips.className = 'citations';
    citations.forEach((c, i) => {
      const chip = document.createElement('span');
      chip.className = 'citation-chip';
      const name = c.file_path.split('/').pop();
      const page = c.page ? ` p.${c.page}` : '';
      chip.textContent = `[${i + 1}] ${name}${page}`;
      chip.title = c.excerpt;
      chips.appendChild(chip);
    });
    el.appendChild(chips);
  }

  chatMessages.appendChild(el);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

// ── Workflows ─────────────────────────────────────────────────────────────────

btnSummarise.addEventListener('click', async () => {
  const fp = summariseInput.value.trim();
  const matterId = getMatterId();
  if (!fp) { alert('Enter a file path first.'); return; }
  if (!matterId) { alert('Enter a matter ID first.'); return; }

  showWorkflowLoading('Summarising…');
  try {
    const res = await apiFetch('/workflows/summarise', {
      method: 'POST',
      body: JSON.stringify({ matter_id: matterId, file_path: fp }),
    });
    showWorkflowResult(formatSummary(res));
    await refreshAuditLog();
  } catch (e) {
    showWorkflowResult(`⚠ Error: ${e.message}`);
  }
});

btnWeeklyReport.addEventListener('click', async () => {
  const matterId = getMatterId();
  if (!matterId) { alert('Enter a matter ID first.'); return; }
  showWorkflowLoading('Generating report…');
  try {
    const res = await apiFetch('/workflows/weekly-report', {
      method: 'POST',
      body: JSON.stringify({ matter_id: matterId }),
    });
    showWorkflowResult(formatReport(res));
    await refreshAuditLog();
  } catch (e) {
    showWorkflowResult(`⚠ Error: ${e.message}`);
  }
});

function showWorkflowLoading(msg) {
  workflowResult.classList.remove('hidden');
  workflowResult.innerHTML = `<span style="color:var(--text-muted)">${escapeHtml(msg)}</span>`;
}

function showWorkflowResult(html) {
  workflowResult.classList.remove('hidden');
  workflowResult.innerHTML = html;
}

function formatSummary(res) {
  const risks = res.key_risks.map(r => `• ${escapeHtml(r)}`).join('\n');
  const actions = res.action_items.map(a => `• ${escapeHtml(a)}`).join('\n');
  return `<h4>Summary</h4>${escapeHtml(res.summary)}`
    + (risks ? `\n\n<h4>Key Risks</h4>${risks}` : '')
    + (actions ? `\n\n<h4>Action Items</h4>${actions}` : '');
}

function formatReport(res) {
  const bullets = res.bullet_summary.map(b => `• ${escapeHtml(b)}`).join('\n');
  const changes = res.top_changes.map(c => `• ${escapeHtml(c)}`).join('\n');
  const items = res.outstanding_items.map(i => `• ${escapeHtml(i)}`).join('\n');
  return `<h4>Bullet Summary</h4>${bullets}`
    + (changes ? `\n\n<h4>Top Changes</h4>${changes}` : '')
    + (items ? `\n\n<h4>Outstanding Items</h4>${items}` : '');
}

// ── Audit log ─────────────────────────────────────────────────────────────────

async function refreshAuditLog() {
  try {
    const entries = await apiFetch('/audit/');
    const recent = entries.slice(-10).reverse();
    auditList.innerHTML = '';
    if (!recent.length) {
      auditList.innerHTML = '<li class="audit-empty">No entries yet.</li>';
      return;
    }
    recent.forEach(e => {
      const li = document.createElement('li');
      const ts = new Date(e.timestamp).toLocaleTimeString();
      li.innerHTML = `<span class="audit-action">${escapeHtml(e.action)}</span> · ${escapeHtml(ts)}`;
      auditList.appendChild(li);
    });
  } catch { /* ignore */ }
}

btnExportLog.addEventListener('click', async () => {
  try {
    await ensureAuthToken();
    const res = await fetch(API + '/audit/export', {
      headers: getRequestHeaders(),
    });
    if (!res.ok) {
      const detail = await res.text().catch(() => '');
      throw new Error(detail || res.statusText);
    }
    const text = await res.text();
    const blob = new Blob([text], { type: 'application/jsonlines' });
    const url = URL.createObjectURL(blob);
    const stamp = new Date().toISOString().split('.')[0].replace(/:/g, '-');
    const a = document.createElement('a');
    a.href = url;
    a.download = `vault-audit-${stamp}.jsonl`;
    a.click();
    URL.revokeObjectURL(url);
  } catch (e) {
    alert(`Export failed: ${e.message}`);
  }
});

// Refresh audit on startup
refreshAuditLog();

// ── Framework selector ────────────────────────────────────────────────────────

async function loadFrameworks() {
  try {
    const frameworks = await apiFetch('/controls/frameworks');
    frameworks.forEach(fw => {
      const opt = document.createElement('option');
      opt.value = fw.framework_id;
      opt.textContent = fw.name;
      frameworkSelect.appendChild(opt);
    });
  } catch { /* API may not be available – fail gracefully */ }
}

frameworkSelect.addEventListener('change', () => {
  selectedFrameworkId = frameworkSelect.value;
});

loadFrameworks();

ensureAuthToken().then((token) => {
  if (!token) {
    setStatus('Authentication required', 'error');
  }
});

// ── Utils ─────────────────────────────────────────────────────────────────────
function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

const { app, BrowserWindow, dialog } = require('electron');
const { spawn } = require('child_process');
const fs = require('fs');
const http = require('http');
const path = require('path');

let backendProcess = null;
let frontendServer = null;
const FRONTEND_HOST = '127.0.0.1';
const FRONTEND_PORT = 4173;

function backendBinaryName() {
  return process.platform === 'win32' ? 'lemonvault-backend.exe' : 'lemonvault-backend';
}

function getBackendPath() {
  if (app.isPackaged) {
    return path.join(
      process.resourcesPath,
      'backend',
      'lemonvault-backend',
      backendBinaryName(),
    );
  }
  return path.resolve(
    __dirname,
    '..',
    'server',
    'dist',
    'lemonvault-backend',
    backendBinaryName(),
  );
}

function getFrontendRoot() {
  if (app.isPackaged) {
    return path.join(process.resourcesPath, 'web-dist');
  }
  return path.resolve(__dirname, '..', 'web', 'dist');
}

function contentType(filePath) {
  if (filePath.endsWith('.html')) return 'text/html; charset=utf-8';
  if (filePath.endsWith('.js')) return 'application/javascript; charset=utf-8';
  if (filePath.endsWith('.css')) return 'text/css; charset=utf-8';
  if (filePath.endsWith('.json')) return 'application/json; charset=utf-8';
  if (filePath.endsWith('.png')) return 'image/png';
  if (filePath.endsWith('.jpg') || filePath.endsWith('.jpeg')) return 'image/jpeg';
  if (filePath.endsWith('.svg')) return 'image/svg+xml';
  if (filePath.endsWith('.ico')) return 'image/x-icon';
  return 'application/octet-stream';
}

function startBackend() {
  const backendPath = getBackendPath();
  if (!fs.existsSync(backendPath)) {
    dialog.showErrorBox(
      'LemonVault backend not found',
      `Expected backend binary at:\n${backendPath}\n\nRun: npm run build`,
    );
    app.quit();
    return;
  }

  backendProcess = spawn(backendPath, [], {
    env: {
      ...process.env,
      BIND_HOST: process.env.BIND_HOST || '127.0.0.1',
      BIND_PORT: process.env.BIND_PORT || '8000',
    },
    stdio: 'inherit',
  });

  backendProcess.on('exit', (code) => {
    if (!app.isQuitting && code !== 0) {
      dialog.showErrorBox('LemonVault backend stopped', `Backend exited with code ${code}.`);
      app.quit();
    }
  });
}

function startFrontendServer() {
  const frontendRoot = getFrontendRoot();
  const indexPath = path.join(frontendRoot, 'index.html');

  if (!fs.existsSync(indexPath)) {
    dialog.showErrorBox(
      'LemonVault frontend not found',
      `Expected frontend build at:\n${indexPath}\n\nRun: npm run build:frontend`,
    );
    app.quit();
    return Promise.reject(new Error(`Missing frontend bundle at ${indexPath}`));
  }

  frontendServer = http.createServer((req, res) => {
    const urlPath = decodeURIComponent((req.url || '/').split('?')[0]);
    const relativePath = urlPath === '/' ? 'index.html' : urlPath.replace(/^\/+/, '');
    const candidatePath = path.resolve(frontendRoot, relativePath);

    if (!candidatePath.startsWith(frontendRoot)) {
      res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end('Forbidden');
      return;
    }

    const fallbackPath = path.join(frontendRoot, 'index.html');
    const filePath = fs.existsSync(candidatePath) ? candidatePath : fallbackPath;
    fs.readFile(filePath, (err, data) => {
      if (err) {
        res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
        res.end('Not found');
        return;
      }
      res.writeHead(200, { 'Content-Type': contentType(filePath) });
      res.end(data);
    });
  });

  return new Promise((resolve, reject) => {
    frontendServer.on('error', reject);
    frontendServer.listen(FRONTEND_PORT, FRONTEND_HOST, resolve);
  });
}

function createWindow() {
  const win = new BrowserWindow({
    width: 1280,
    height: 820,
    minWidth: 1024,
    minHeight: 700,
    title: 'LemonVault',
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      preload: path.join(__dirname, 'preload.cjs'),
    },
  });

  win.loadURL(`http://${FRONTEND_HOST}:${FRONTEND_PORT}`);
}

app.whenReady().then(async () => {
  startBackend();
  await startFrontendServer();
  createWindow();
});

app.on('before-quit', () => {
  app.isQuitting = true;
  if (backendProcess && !backendProcess.killed) {
    backendProcess.kill('SIGTERM');
  }
  if (frontendServer) {
    frontendServer.close();
  }
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', () => {
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow();
  }
});

const { app, BrowserWindow, dialog } = require('electron');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

let backendProcess = null;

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

function getFrontendPath() {
  if (app.isPackaged) {
    return path.join(process.resourcesPath, 'web-dist', 'index.html');
  }
  return path.resolve(__dirname, '..', 'web', 'dist', 'index.html');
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
    }
  });
}

function createWindow() {
  const frontendPath = getFrontendPath();
  if (!fs.existsSync(frontendPath)) {
    dialog.showErrorBox(
      'LemonVault frontend not found',
      `Expected frontend build at:\n${frontendPath}\n\nRun: npm run build:frontend`,
    );
    app.quit();
    return;
  }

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

  win.loadFile(frontendPath);
}

app.whenReady().then(() => {
  startBackend();
  createWindow();
});

app.on('before-quit', () => {
  app.isQuitting = true;
  if (backendProcess && !backendProcess.killed) {
    backendProcess.kill('SIGTERM');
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

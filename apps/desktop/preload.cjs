const { contextBridge } = require('electron');

contextBridge.exposeInMainWorld('lemonVaultDesktop', {
  apiBase: 'http://127.0.0.1:8000',
});

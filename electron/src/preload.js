// Minimal preload (empty, reserved for safe IPC)
const { contextBridge } = require('electron');
contextBridge.exposeInMainWorld('electronAPI', {});

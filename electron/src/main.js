// Electron main.js
const { app, BrowserWindow, dialog } = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const http = require('http');

const PGADMIN_PORT = process.env.PGADMIN_PORT || 5050;
const PGADMIN_HOST = process.env.PGADMIN_HOST || '127.0.0.1';
const START_TIMEOUT_MS = 20000; // 20s

function resourcesPath() {
  return process.resourcesPath || path.join(__dirname, '..');
}

function pgadminBinaryPath() {
  return path.join(resourcesPath(), 'pgadmin', process.platform === 'linux' ? 'pgadmin4-desktop' : 'pgadmin4-desktop.exe');
}

function waitForUrl(host, port, timeoutMs) {
  return new Promise((resolve, reject) => {
    const start = Date.now();
    (function ping() {
      const req = http.request({ method: 'HEAD', host, port, path: '/' }, res => {
        resolve();
      });
      req.on('error', () => {
        if (Date.now() - start > timeoutMs) {
          reject(new Error('timed out waiting for pgAdmin to start'));
        } else {
          setTimeout(ping, 300);
        }
      });
      req.setTimeout(1000, () => req.abort());
      req.end();
    })();
  });
}

let childProc = null;
async function startPgAdmin() {
  const bin = pgadminBinaryPath();
  console.log('Starting pgAdmin binary', bin);
  childProc = spawn(bin, [], {
    env: Object.assign({}, process.env, {
      PGADMIN_PORT: String(PGADMIN_PORT),
      PGADMIN_HOST: PGADMIN_HOST,
      PGADMIN_DATA_DIR: path.join(app.getPath('userData'), 'pgadmin-data')
    }),
    stdio: ['ignore', 'pipe', 'pipe']
  });

  childProc.stdout.on('data', (d) => console.log('[pgadmin stdout]', d.toString()));
  childProc.stderr.on('data', (d) => console.error('[pgadmin stderr]', d.toString()));
  childProc.on('exit', (code, sig) => console.log('pgAdmin exited', code, sig));

  await waitForUrl(PGADMIN_HOST, PGADMIN_PORT, START_TIMEOUT_MS);
}

function createWindow() {
  const w = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    }
  });
  w.loadURL(`http://${PGADMIN_HOST}:${PGADMIN_PORT}/`);
}

app.whenReady().then(async () => {
  try {
    await startPgAdmin();
    createWindow();
  } catch (err) {
    console.error('Failed to start pgAdmin:', err);
    dialog.showErrorBox('Startup failed', `Failed to start embedded pgAdmin: ${err.message}`);
    app.quit();
  }
});

app.on('window-all-closed', () => {
  if (childProc) {
    childProc.kill();
  }
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

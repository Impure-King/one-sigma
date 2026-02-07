const electron = require('electron');
console.log('Electron module:', electron);
console.log('app:', electron?.app);
const { app, BrowserWindow } = electron;
import path from 'path';
const { spawn } = require('child_process');

let backendProcess: any = null;
const BACKEND_PORT = 8000; // Default FastAPI port

function startBackend() {
    const isDev = process.env.NODE_ENV === 'development';
    // TODO: Use packaged python executable in production
    const pythonCmd = 'python3';
    const scriptPath = path.join(__dirname, '../../backend/main.py'); // Adjust path based on build structure

    if (isDev) {
        console.log('Starting backend using python:', scriptPath);
        backendProcess = spawn(pythonCmd, ['-m', 'uvicorn', 'backend.main:app', '--host', '127.0.0.1', '--port', String(BACKEND_PORT), '--reload'], {
            cwd: path.join(__dirname, '../../'),
            stdio: 'inherit'
        });
    } else {
        // Production logic (packaged executable)
        console.log('Production mode not yet fully implemented for backend spawn');
    }

    if (backendProcess) {
        backendProcess.on('error', (err: Error) => {
            console.error('Failed to start backend process:', err);
        });
        backendProcess.on('exit', (code: number | null, signal: NodeJS.Signals | null) => {
            console.log(`Backend process exited with code ${code} and signal ${signal}`);
        });
    }
}

function killBackend() {
    if (backendProcess) {
        console.log('Killing backend process...');
        backendProcess.kill();
        backendProcess = null;
    }
}

// Handle Squirrel startup events on Windows
if (process.platform === 'win32' && process.argv.includes('--squirrel-firstrun')) {
    app.quit();
}

function createWindow() {
    const win = new BrowserWindow({
        width: 1200,
        height: 800,
        webPreferences: {
            preload: path.join(__dirname, 'preload.js'),
            nodeIntegration: false,
            contextIsolation: true,
        },
    });

    // Load the index.html of the app.
    if (process.env.VITE_DEV_SERVER_URL) {
        win.loadURL(process.env.VITE_DEV_SERVER_URL);
        // Open the DevTools.
        win.webContents.openDevTools();
    } else {
        win.loadFile(path.join(__dirname, '../dist/index.html'));
    }
}

app.whenReady().then(() => {
    startBackend();
    createWindow();

    app.on('activate', () => {
        if (BrowserWindow.getAllWindows().length === 0) {
            createWindow();
        }
    });
});

app.on('window-all-closed', () => {
    killBackend();
    if (process.platform !== 'darwin') {
        app.quit();
    }
});

app.on('before-quit', () => {
    killBackend();
});

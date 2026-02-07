const { contextBridge } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
    // Example API
    // You can add IPC methods here later
    checkBackendStatus: () => fetch('http://127.0.0.1:8000/').then(res => res.json())
});

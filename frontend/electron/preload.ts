import { contextBridge, ipcRenderer } from 'electron';

contextBridge.exposeInMainWorld('electronAPI', {
    // Example API
    sendMessage: (message: string) => ipcRenderer.send('message', message),
    checkBackendStatus: () => fetch('http://127.0.0.1:8000/').then(res => res.json())
});

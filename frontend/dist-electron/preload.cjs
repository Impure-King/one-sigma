var contextBridge = require('electron').contextBridge;
contextBridge.exposeInMainWorld('electronAPI', {
    // Example API
    // You can add IPC methods here later
    checkBackendStatus: function () { return fetch('http://127.0.0.1:8000/').then(function (res) { return res.json(); }); }
});
//# sourceMappingURL=preload.js.map
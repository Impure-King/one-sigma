import { useState, useEffect } from 'react'
import { HashRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import NewTest from './pages/NewTest';
import RunTest from './pages/RunTest';
import Reports from './pages/Reports';
import Settings from './pages/Settings';

function App() {
  const [status, setStatus] = useState<string>('Checking backend...')

  useEffect(() => {
    // Check if electronAPI is available (for Electron) or mock it/use fetch (for web)
    if (window.electronAPI) {
      window.electronAPI.checkBackendStatus()
        .then((data: any) => setStatus('Backend connected: ' + JSON.stringify(data)))
        .catch((err: any) => setStatus('Backend error: ' + err));
    } else {
      // Fallback for web dev
      fetch('http://127.0.0.1:8000/')
        .then(res => res.json())
        .then(data => setStatus('Backend connected: ' + data.status))
        .catch(() => setStatus('Backend disconnected'));
    }
  }, [])

  return (
    <Router>
      <div className="flex h-screen bg-gray-950 text-white">
        <Sidebar />

        <main className="flex-1 overflow-auto">
          {/* Status Bar */}
          <div className="bg-gray-800 text-xs px-4 py-1 border-b border-gray-700 flex justify-between">
            <span>One Sigma v0.1.0</span>
            <span className={status.includes('error') || status.includes('disconnected') ? 'text-red-400' : 'text-green-400'}>
              {status}
            </span>
          </div>

          <div className="p-0">
            <Routes>
              <Route path="/" element={<Navigate to="/new" replace />} />
              <Route path="/new" element={<NewTest />} />
              <Route path="/run" element={<RunTest />} />
              <Route path="/reports" element={<Reports />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </div>
        </main>
      </div>
    </Router>
  )
}

export default App

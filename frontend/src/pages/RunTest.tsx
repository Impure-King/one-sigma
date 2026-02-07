import React, { useState, useEffect } from 'react';
import { StopCircle, Activity, Terminal } from 'lucide-react';

import { api } from '../api';

const RunTest = () => {
    const [logs, setLogs] = useState<string[]>([]);
    const [step, setStep] = useState(0);
    const [isRunning, setIsRunning] = useState(true);
    const [screenshotUrl, setScreenshotUrl] = useState<string | null>(null);

    // Poll status
    useEffect(() => {
        const interval = setInterval(async () => {
            try {
                const status = await api.getAgentStatus();
                setIsRunning(status.running);

                if (status.running) {
                    // Update logs/screenshot (mock logic for now as backend doesn't serve real-time logs yet)
                    setStep(prev => prev + 1);
                    // setScreenshotUrl we can implement if we expose latest screenshot endpoint
                }
            } catch (err) {
                console.error("Failed to poll status", err);
            }
        }, 2000);

        return () => clearInterval(interval);
    }, []);

    const handleStop = async () => {
        try {
            await api.stopAgent();
            setIsRunning(false);
            setLogs(prev => ["Test stopped by user.", ...prev]);
        } catch (err) {
            console.error("Failed to stop agent", err);
        }
    };

    return (
        <div className="flex h-full flex-col">
            {/* Header */}
            <div className="p-6 border-b border-gray-800 bg-gray-900 flex justify-between items-center">
                <div>
                    <h1 className="text-xl font-semibold text-white flex items-center gap-2">
                        <Activity className="text-green-500 animate-pulse" size={20} />
                        Live Test Run
                    </h1>
                    <p className="text-sm text-gray-400">Persona: Default User • VM: OneSigma_Win10</p>
                </div>

                <button
                    onClick={handleStop}
                    disabled={!isRunning}
                    className={`px-4 py-2 rounded-lg flex items-center gap-2 font-medium transition-colors ${isRunning
                        ? 'bg-red-500/10 text-red-500 hover:bg-red-500/20 border border-red-500/50'
                        : 'bg-gray-800 text-gray-500 cursor-not-allowed border border-gray-700'
                        }`}
                >
                    <StopCircle size={18} />
                    {isRunning ? 'Stop Test' : 'Stopped'}
                </button>
            </div>

            {/* Main Content */}
            <div className="flex-1 flex overflow-hidden">
                {/* Visual Feed */}
                <div className="flex-1 bg-black p-4 flex flex-col items-center justify-center relative border-r border-gray-800">
                    {/* Placeholder for VM stream */}
                    <div className="w-full max-w-4xl aspect-video bg-gray-900 rounded border border-gray-800 flex items-center justify-center overflow-hidden relative">
                        {step > 0 ? (
                            <div className="absolute inset-0 flex items-center justify-center bg-gray-800 text-gray-500">
                                {/* In real app, this would be an <img> tag with src pointing to backend screenshot endpoint */}
                                <span className="text-2xl font-mono">LIVE SCREENSHOT FEED (Mock)</span>
                            </div>
                        ) : (
                            <span className="text-gray-500">Waiting for stream...</span>
                        )}

                        {/* Overlay Info */}
                        <div className="absolute top-4 left-4 bg-black/50 backdrop-blur px-3 py-1 rounded text-xs text-white">
                            Time: {new Date().toLocaleTimeString()}
                        </div>
                    </div>
                </div>

                {/* Logs Sidebar */}
                <div className="w-96 bg-gray-900 flex flex-col border-l border-gray-800">
                    <div className="p-4 border-b border-gray-800 bg-gray-850">
                        <h2 className="text-sm font-semibold text-white flex items-center gap-2">
                            <Terminal size={16} />
                            Action Logs
                        </h2>
                    </div>

                    <div className="flex-1 overflow-auto p-4 font-mono text-xs space-y-2">
                        {logs.map((log, i) => (
                            <div key={i} className="flex gap-2">
                                <span className="text-gray-500">[{new Date().toLocaleTimeString()}]</span>
                                <span className="text-green-400">{log}</span>
                            </div>
                        ))}
                        {logs.length === 0 && (
                            <span className="text-gray-600 italic">Initializing agent...</span>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default RunTest;

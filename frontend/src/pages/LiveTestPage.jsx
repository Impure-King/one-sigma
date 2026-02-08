import React, { useEffect, useState, useRef } from 'react';
import './LiveTestPage.css';

const LiveTestPage = () => {
    const [logs, setLogs] = useState([]);
    const [isRunning, setIsRunning] = useState(true);
    const wsRef = useRef(null);
    const bottomRef = useRef(null);

    useEffect(() => {
        // Connect to WebSocket
        wsRef.current = new WebSocket('ws://localhost:8000/ws/logs');

        wsRef.current.onmessage = (event) => {
            const log = JSON.parse(event.data);
            setLogs((prev) => [...prev, log]);
        };

        wsRef.current.onclose = () => {
            console.log('WebSocket disconnected');
        };

        return () => {
            if (wsRef.current) wsRef.current.close();
        };
    }, []);

    useEffect(() => {
        // Auto-scroll to bottom
        bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [logs]);

    const handleStop = async () => {
        try {
            await fetch('http://localhost:8000/api/test/stop', { method: 'POST' });
            setIsRunning(false);
        } catch (error) {
            console.error('Error stopping test:', error);
        }
    };

    return (
        <div className="page-container live-test-page">
            <div className="live-header">
                <h2>Live Test Feed</h2>
                <div className="status-indicator">
                    {isRunning ? (
                        <>
                            <span className="pulse-dot"></span>
                            Running...
                        </>
                    ) : (
                        <span style={{ color: '#ff4757' }}>Stopped</span>
                    )}
                </div>
            </div>

            <div className="terminal-feed">
                {logs.map((log, index) => (
                    <div key={index} className="log-line">
                        <span className="timestamp">{log.timestamp}</span>
                        <span className={log.type}>
                            {log.type === 'thought' ? `AI Thought: ${log.content}` : log.content}
                        </span>
                    </div>
                ))}
                {logs.length === 0 && (
                    <div className="log-line">
                        <span className="info">Waiting for agent to start...</span>
                    </div>
                )}
                <div ref={bottomRef} />
            </div>

            <div className="controls">
                <button
                    className="btn-stop"
                    onClick={handleStop}
                    disabled={!isRunning}
                    style={{ opacity: isRunning ? 1 : 0.5 }}
                >
                    Stop Test
                </button>
            </div>
        </div>
    );
};

export default LiveTestPage;

import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import './NewTestPage.css';

const NewTestPage = () => {
    const navigate = useNavigate();
    const [filePath, setFilePath] = useState('');
    const [agentType, setAgentType] = useState('Standard');

    const handleStartTest = async (e) => {
        e.preventDefault();
        if (!filePath) {
            alert('Please select a file first.');
            return;
        }

        try {
            const response = await fetch('http://localhost:8000/api/test/start', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    filePath: filePath,
                    agentType: agentType
                }),
            });

            const data = await response.json();
            if (data.status === 'success') {
                navigate('/live-test');
            } else {
                alert('Failed to start test: ' + data.message);
            }
        } catch (error) {
            console.error('Error starting test:', error);
            alert('Error connecting to backend');
        }
    };

    return (
        <div className="page-container new-test-page">
            <div className="glass-card">
                <h2 className="title">New Test</h2>
                <form onSubmit={handleStartTest} className="test-form">
                    <div className="form-group">
                        <label htmlFor="file-path" className="form-label">
                            Enter .exe File Path
                        </label>
                        <input
                            id="file-path"
                            type="text"
                            placeholder="C:\\path\\to\\myapp.exe"
                            value={filePath}
                            onChange={(e) => setFilePath(e.target.value)}
                            className="text-input"
                        />
                    </div>

                    <div className="form-group">
                        <label htmlFor="agent-select" className="vis-hidden">Select Agent Type</label>
                        <select
                            id="agent-select"
                            value={agentType}
                            onChange={(e) => setAgentType(e.target.value)}
                            className="custom-select"
                        >
                            <option value="Standard">Standard User</option>
                            <option value="Senior">Senior (Novice)</option>
                            <option value="Power User">Power User</option>
                        </select>
                    </div>

                    <button type="submit" className="btn-primary">
                        Start Test
                    </button>
                </form>
            </div>
        </div>
    );
};

export default NewTestPage;

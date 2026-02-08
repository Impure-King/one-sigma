import React, { useEffect, useState } from 'react';

const ReportsPage = () => {
    const [reports, setReports] = useState([]);
    const [selectedSummary, setSelectedSummary] = useState('');
    const [error, setError] = useState('');

    useEffect(() => {
        const fetchReports = async () => {
            try {
                const res = await fetch('http://localhost:8000/api/reports');
                if (!res.ok) throw new Error('Failed to fetch');
                const data = await res.json();
                setReports(data);
                setError('');
            } catch (err) {
                setReports([]);
                setError('Could not load reports from backend.');
            }
        };
        fetchReports();
    }, []);

    const viewSummary = async (name) => {
        try {
            const res = await fetch(`http://localhost:8000/api/reports/${name}/summary`);
            if (!res.ok) throw new Error('No summary');
            const text = await res.text();
            setSelectedSummary(text);
        } catch (e) {
            setSelectedSummary('No summary available for this report.');
        }
    };

    return (
        <div style={{ padding: '2rem' }}>
            <h1>Reports Database</h1>
            <div style={{ marginBottom: 12 }}>
                <button onClick={() => window.location.reload()}>Refresh</button>
            </div>
            {error && <p style={{ color: '#ff6b6b' }}>{error}</p>}
            {reports.length === 0 && !error && <p style={{ color: '#aaa', marginTop: '1rem' }}>No reports available yet.</p>}
            {reports.length > 0 && (
                <div style={{ display: 'flex', gap: '2rem' }}>
                    <div style={{ minWidth: 300 }}>
                        <h3>Available Reports</h3>
                        <ul>
                            {reports.map((r) => (
                                <li key={r} style={{ marginBottom: 8 }}>
                                    <strong>{r}</strong>
                                    <div>
                                        <button onClick={() => viewSummary(r)} style={{ marginTop: 6 }}>View Summary</button>
                                    </div>
                                </li>
                            ))}
                        </ul>
                    </div>

                    <div style={{ flex: 1 }}>
                        <h3>Report Summary</h3>
                        <div style={{ whiteSpace: 'pre-wrap', background: '#0b0b0b', color: '#e6e6e6', padding: 12, borderRadius: 6, minHeight: 200 }}>
                            {selectedSummary || 'Select a report to view its summary.'}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default ReportsPage;

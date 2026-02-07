import React, { useState } from 'react';
import { FileText, Calendar, Clock, ChevronRight, CheckCircle, XCircle } from 'lucide-react';

interface Report {
    id: string;
    date: string;
    duration: string;
    persona: string;
    status: 'passed' | 'failed' | 'completed';
    steps: number;
}

const Reports = () => {
    const [reports] = useState<Report[]>([
        { id: 'rep_001', date: '2023-10-27 14:30', duration: '5m 12s', persona: 'Average User', status: 'completed', steps: 12 },
        { id: 'rep_002', date: '2023-10-27 15:45', duration: '2m 05s', persona: 'Power User', status: 'failed', steps: 4 },
        { id: 'rep_003', date: '2023-10-28 09:15', duration: '7m 30s', persona: 'Senior User', status: 'completed', steps: 25 },
    ]);

    const [selectedReport, setSelectedReport] = useState<string | null>(null);

    return (
        <div className="flex h-full">
            {/* List View */}
            <div className={`${selectedReport ? 'w-1/3' : 'w-full'} flex flex-col border-r border-gray-800 transition-all duration-300`}>
                <div className="p-6 border-b border-gray-800 bg-gray-900">
                    <h1 className="text-2xl font-bold text-white mb-2">Test Reports</h1>
                    <p className="text-gray-400">History of all agent sessions.</p>
                </div>

                <div className="flex-1 overflow-auto p-4 space-y-2">
                    {reports.map((report) => (
                        <div
                            key={report.id}
                            onClick={() => setSelectedReport(report.id)}
                            className={`p-4 rounded-xl border cursor-pointer transition-all hover:border-gray-600 ${selectedReport === report.id
                                    ? 'bg-gray-800 border-blue-500'
                                    : 'bg-gray-900 border-gray-800'
                                }`}
                        >
                            <div className="flex justify-between items-start mb-2">
                                <div className="flex items-center gap-2">
                                    {report.status === 'completed' ? (
                                        <CheckCircle size={16} className="text-green-500" />
                                    ) : (
                                        <XCircle size={16} className="text-red-500" />
                                    )}
                                    <span className="font-semibold text-white">{report.persona}</span>
                                </div>
                                <span className="text-xs text-gray-500 font-mono">{report.id}</span>
                            </div>

                            <div className="flex items-center gap-4 text-xs text-gray-400">
                                <div className="flex items-center gap-1">
                                    <Calendar size={12} />
                                    {report.date}
                                </div>
                                <div className="flex items-center gap-1">
                                    <Clock size={12} />
                                    {report.duration}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Detail View */}
            {selectedReport && (
                <div className="flex-1 bg-gray-950 flex flex-col">
                    <div className="p-6 border-b border-gray-800 bg-gray-900 flex justify-between items-center">
                        <h2 className="text-xl font-bold text-white">Report Details</h2>
                        <button
                            onClick={() => setSelectedReport(null)}
                            className="text-gray-400 hover:text-white"
                        >
                            Close
                        </button>
                    </div>

                    <div className="flex-1 p-8 overflow-auto">
                        <div className="prose prose-invert max-w-none">
                            <h3>Summary</h3>
                            <p>
                                Evaluation of **One Sigma App** using **{reports.find(r => r.id === selectedReport)?.persona}** persona.
                            </p>

                            <div className="bg-gray-900 p-4 rounded-lg my-4 border border-gray-800">
                                <h4 className="mt-0">UX Insights</h4>
                                <ul className="list-disc pl-4 space-y-2">
                                    <li>Agent successfully navigated to the main dashboard.</li>
                                    <li>Found the "Settings" button slightly confusing due to low contrast.</li>
                                    <li>Task completion time was within expected range.</li>
                                </ul>
                            </div>

                            <h3>Session Log</h3>
                            <div className="space-y-4">
                                {[1, 2, 3].map((step) => (
                                    <div key={step} className="border border-gray-800 rounded-lg p-4 bg-gray-900/50">
                                        <div className="flex justify-between mb-2">
                                            <span className="font-bold text-blue-400">Step {step}</span>
                                            <span className="text-xs text-gray-500">14:32:{10 + step * 5}</span>
                                        </div>
                                        <p className="mb-2 text-sm">Action: Clicked on "Get Started" button.</p>
                                        <div className="aspect-video bg-black rounded flex items-center justify-center text-gray-700 text-xs">
                                            screenshot_step_{step}.png
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {!selectedReport && (
                <div className="flex-1 flex items-center justify-center text-gray-500 flex-col gap-4">
                    <FileText size={48} className="opacity-20" />
                    <p>Select a report to view details</p>
                </div>
            )}
        </div>
    );
};

export default Reports;

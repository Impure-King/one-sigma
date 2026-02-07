import { useState } from 'react';
import { Upload, Play, User } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

import { api } from '../api';

const NewTest = () => {
    const navigate = useNavigate();
    const [filePath, setFilePath] = useState('');
    const [persona, setPersona] = useState('default');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [personas] = useState<string[]>(['default', 'power_user', 'senior']);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            const apiKey = localStorage.getItem('google_api_key') || undefined;
            await api.startAgent(persona, apiKey);
            navigate('/run');
        } catch (err) {
            setError('Failed to start agent. Is the backend running?');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="p-8 max-w-4xl mx-auto">
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-white mb-2">New Test Run</h1>
                <p className="text-gray-400">Configure your test environment and agent persona.</p>
                {error && (
                    <div className="mt-4 p-3 bg-red-900/30 border border-red-500/50 rounded-lg text-red-400 text-sm">
                        {error}
                    </div>
                )}
            </div>

            <form onSubmit={handleSubmit} className="space-y-6">
                {/* Application Selection */}
                <div className="bg-gray-900 p-6 rounded-xl border border-gray-800">
                    <h2 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                        <Upload size={20} className="text-blue-500" />
                        Target Application
                    </h2>

                    <div className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium text-gray-400 mb-2">
                                Executable Path (.exe)
                            </label>
                            <div className="flex gap-2">
                                <input
                                    type="text"
                                    value={filePath}
                                    onChange={(e) => setFilePath(e.target.value)}
                                    placeholder="C:\Path\To\Your\App.exe"
                                    className="flex-1 bg-gray-950 border border-gray-700 rounded-lg px-4 py-3 text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all"
                                    required
                                />
                                <button
                                    type="button"
                                    className="px-6 py-3 bg-gray-800 text-white rounded-lg hover:bg-gray-700 transition-colors font-medium border border-gray-700"
                                >
                                    Browse
                                </button>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Persona Selection */}
                <div className="bg-gray-900 p-6 rounded-xl border border-gray-800">
                    <h2 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                        <User size={20} className="text-purple-500" />
                        Agent Persona
                    </h2>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        {personas.map((p) => (
                            <div
                                key={p}
                                onClick={() => setPersona(p)}
                                className={`cursor-pointer p-4 rounded-lg border transition-all ${persona === p
                                    ? 'bg-purple-900/20 border-purple-500 ring-1 ring-purple-500'
                                    : 'bg-gray-950 border-gray-700 hover:border-gray-600'
                                    }`}
                            >
                                <div className="flex items-center justify-between mb-2">
                                    <span className="font-medium text-white capitalize">{p.replace('_', ' ')}</span>
                                    {persona === p && <div className="w-2 h-2 rounded-full bg-purple-500"></div>}
                                </div>
                                <p className="text-sm text-gray-400">
                                    {p === 'default' && "Balanced traits for general testing."}
                                    {p === 'power_user' && "Explores advanced features and edge cases."}
                                    {p === 'senior' && "Focuses on accessibility and clear navigation."}
                                </p>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Action Bar */}
                <div className="flex justify-end pt-4">
                    <button
                        type="submit"
                        disabled={loading || !filePath}
                        className={`
                flex items-center gap-2 px-8 py-4 rounded-lg font-bold text-lg transition-all
                ${loading || !filePath
                                ? 'bg-gray-800 text-gray-500 cursor-not-allowed'
                                : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 text-white shadow-lg hover:shadow-blue-500/25'}
            `}
                    >
                        {loading ? (
                            <span>Starting VM...</span>
                        ) : (
                            <>
                                <Play size={20} fill="currentColor" />
                                <span>Start Test Run</span>
                            </>
                        )}
                    </button>
                </div>
            </form>
        </div>
    );
};

export default NewTest;

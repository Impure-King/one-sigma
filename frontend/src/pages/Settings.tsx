import React, { useState, useEffect } from 'react';
import { Save, Key } from 'lucide-react';

const Settings = () => {
    const [apiKey, setApiKey] = useState('');
    const [saved, setSaved] = useState(false);

    useEffect(() => {
        const storedKey = localStorage.getItem('google_api_key');
        if (storedKey) {
            setApiKey(storedKey);
        }
    }, []);

    const handleSave = (e: React.FormEvent) => {
        e.preventDefault();
        localStorage.setItem('google_api_key', apiKey);
        setSaved(true);
        setTimeout(() => setSaved(false), 3000);
    };

    return (
        <div className="p-8 max-w-4xl mx-auto">
            <h1 className="text-3xl font-bold text-white mb-8">Settings</h1>

            <div className="bg-gray-900 p-6 rounded-xl border border-gray-800">
                <h2 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                    <Key size={20} className="text-yellow-500" />
                    API Configuration
                </h2>

                <form onSubmit={handleSave} className="space-y-4">
                    <div>
                        <label className="block text-sm font-medium text-gray-400 mb-2">
                            Google Gemini API Key
                        </label>
                        <input
                            type="password"
                            value={apiKey}
                            onChange={(e) => setApiKey(e.target.value)}
                            placeholder="AIzaSy..."
                            className="w-full bg-gray-950 border border-gray-700 rounded-lg px-4 py-3 text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all"
                        />
                        <p className="text-xs text-gray-500 mt-2">
                            Required for the agent to use Gemini 1.5 Pro/Flash models.
                            Key is stored locally in your browser.
                        </p>
                    </div>

                    <div className="flex items-center gap-4">
                        <button
                            type="submit"
                            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-500 transition-colors font-medium flex items-center gap-2"
                        >
                            <Save size={18} />
                            Save Settings
                        </button>

                        {saved && (
                            <span className="text-green-500 text-sm animate-fade-in">
                                Settings saved successfully!
                            </span>
                        )}
                    </div>
                </form>
            </div>

            <div className="mt-8 bg-gray-900 p-6 rounded-xl border border-gray-800 opacity-50">
                <h2 className="text-xl font-semibold text-white mb-4">
                    General Preferences
                </h2>
                <p className="text-gray-500">More settings coming soon...</p>
            </div>
        </div>
    );
};

export default Settings;

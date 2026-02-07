const API_URL = 'http://127.0.0.1:8000';

export const api = {
    checkHealth: async () => {
        const res = await fetch(`${API_URL}/`);
        return res.json();
    },

    startAgent: async (persona: string = 'default', apiKey?: string) => {
        let url = `${API_URL}/agent/start?persona=${persona}`;
        if (apiKey) {
            url += `&api_key=${apiKey}`;
        }
        const res = await fetch(url, {
            method: 'POST',
        });
        if (!res.ok) throw new Error('Failed to start agent');
        return res.json();
    },

    stopAgent: async () => {
        const res = await fetch(`${API_URL}/agent/stop`, {
            method: 'POST',
        });
        if (!res.ok) throw new Error('Failed to stop agent');
        return res.json();
    },

    getAgentStatus: async () => {
        const res = await fetch(`${API_URL}/agent/status`);
        if (!res.ok) throw new Error('Failed to get status');
        return res.json();
    }
};

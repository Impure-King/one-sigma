# One Sigma

**One Sigma** is an AI-powered QA agent that simulates real users interacting with your Windows applications inside sandboxed virtual machines.

## Features

- **Persona-Driven Testing**: Select from predefined personas (Default, Power User, Senior) or create custom ones.
- **AI-Powered Decisions**: Uses Google Gemini 1.5 Flash to analyze screenshots and decide actions.
- **Structured Reports**: Generates Markdown reports with action logs and reasoning traces.
- **Modern UI**: React/Electron frontend with a dark theme and intuitive navigation.

---

## Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.11+
- **VirtualBox** (optional, for VM sandbox testing)
- **Google API Key** (for Gemini AI)

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/one-sigma.git
cd one-sigma
```

### 2. Setup Backend

```bash
cd backend
pip install -r requirements.txt
```

### 3. Setup Frontend

```bash
cd frontend
npm install
```

### 4. Setup Agent

```bash
cd agent
pip install -r requirements.txt
```

---

## Running the Application

### Step 1: Start the Backend

```bash
cd backend
python3 -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

You should see: `Uvicorn running on http://0.0.0.0:8000`

### Step 2: Start the Frontend (Web Dev Mode)

```bash
cd frontend
npm run dev
```

Open your browser to `http://localhost:5173`.

---

## Usage

1. **Configure API Key**: Go to **Settings** and enter your Google Gemini API Key.
2. **Start a Test**: Go to **New Test**, enter an executable path (e.g., `C:\App.exe`), select a persona, and click **Start Test Run**.
3. **Monitor Progress**: The **Run** page shows live agent status and logs.
4. **View Reports**: After the agent stops, check the **Reports** page for the generated Markdown report.

---

## Project Structure

```
one-sigma/
├── agent/           # Python agent (perception-action loop)
│   ├── agent.py     # Main agent class
│   ├── persona.py   # Persona definitions
│   └── requirements.txt
├── backend/         # FastAPI backend
│   ├── main.py      # API endpoints
│   └── services/    # VBox wrapper, report generator
├── frontend/        # React + Vite frontend
│   └── src/
│       ├── pages/   # NewTest, RunTest, Reports, Settings
│       └── components/
└── README.md
```

---

## Testing Without VirtualBox

For local testing without a VM:
1. The agent will run in **mock mode** (no real screenshots or input).
2. Set `GOOGLE_API_KEY` environment variable or use the Settings page.
3. Run `python agent/agent.py` directly to test the agent loop.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `Backend disconnected` in UI | Ensure the backend is running on port 8000. |
| `GOOGLE_API_KEY not found` | Add your API key via Settings or set the env variable. |
| `mss/pyautogui import error` | These need a display; the agent falls back to mock mode. |

---

## License

MIT License - see [LICENSE.md](LICENSE.md) for details.

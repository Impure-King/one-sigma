# One Sigma - Phase 3 (Host Application)

## New Features
- **Sidebar Navigation**: Navigate between test configuration, live monitoring, and reports.
- **New Test Page**: Configure and start a new test run with a specific persona.
- **Run Page**: Monitor the live status of the agent, including logs and status updates.
- **Reports Page**: View a history of past test runs.
- **Backend Integration**: The frontend now communicates with the Python backend to control the agent.

## Running the Full Application

1.  **Start the Backend**
    ```bash
    cd backend
    python3 -m uvicorn main:app --reload
    ```

2.  **Start the Frontend**
    Open a new terminal:
    ```bash
    cd frontend
    npm run dev
    ```

3.  **Access the App**
    - Open your browser (or Electron app if built) to the URL provided by Vite (usually `http://localhost:5173`).
    - The status bar should show "Backend connected".

## Usage Flow
1.  Go to **New Test**.
2.  Enter a dummy path for the executable (e.g., `C:\App.exe`).
3.  Select a **Persona** (e.g., Power User).
4.  Click **Start Test Run**.
5.  You will be redirected to the **Run Page**.
6.  Observe the agent logs mocking the test process.
7.  Click **Stop Test** to end the session.

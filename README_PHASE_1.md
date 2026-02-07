# One Sigma - Phase 1

## Prerequisites
- Node.js (v18+)
- Python (v3.11+)
- VirtualBox (for Phase 2, but good to have installed)

## Setup

1.  **Frontend**
    ```bash
    cd frontend
    npm install
    ```

2.  **Backend & Agent**
    ```bash
    cd backend
    pip install -r requirements.txt
    cd ../agent
    pip install -r requirements.txt
    ```

## Running the App

1.  **Development Mode**
    In the `frontend` directory:
    ```bash
    npm run dev
    ```
    This will start the Vite dev server and launch the Electron window. The Electron main process will attempt to spawn the Python backend at `http://127.0.0.1:8000`.

2.  **Verify Connection**
    - The application window should open.
    - You should see "Backend connected: ..." in the main view if the communication is working.

## Troubleshooting
- If the backend doesn't connect, ensure `python3` is in your PATH and has the required dependencies installed.
- You can run the backend manually to debug:
  ```bash
  cd backend
  python3 -m uvicorn main:app --reload
  ```

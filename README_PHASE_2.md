# One Sigma - Phase 2 (Core Features)

## New Features
- **VBoxManage Wrapper**: Python service to control VirtualBox VMs (`backend/services/vbox.py`).
- **Agent Perception Loop**: Core loop for screenshot -> decision -> action (`agent/agent.py`).
- **Persona Management**: Load and define agent personas (`agent/persona.py`).
- **Report Generation**: Automatic Markdown report generation after agent session.

## Running the Agent (Standalone)

You can run the agent independently to test the perception loop and report generation.

1.  **Navigate to Agent Directory**
    ```bash
    cd agent
    ```

2.  **Run Agent**
    ```bash
    python3 agent.py
    ```
    - The agent will run in a loop (mock mode if no display).
    - It will generate screenshots in `agent_output/screenshots`.
    - Press `Ctrl+C` to stop the agent.
    - Upon stopping, a report will be generated in `agent_output/report_Average_User.md`.

## Testing the Backend VBox Service

1.  **Start Backend**
    ```bash
    cd backend
    python3 -m uvicorn main:app --reload
    ```

2.  **Test Endpoints**
    - List VMs: `GET http://127.0.0.1:8000/vms`
    - Start VM: `POST http://127.0.0.1:8000/vms/MyVM/start`
    - Stop VM: `POST http://127.0.0.1:8000/vms/MyVM/stop`

    *Note: If VBoxManage is not found, the service defaults to Mock Mode.*

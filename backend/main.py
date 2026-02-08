from fastapi import FastAPI, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from models import TestConfig
from ws_manager import manager
import sys
import os
import asyncio
import json

# Add project root to path to import agent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.core import AgentCore
from fastapi import HTTPException
from fastapi.responses import FileResponse
import glob

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instance
active_agent = None

async def broadcast_log(log_entry):
    await manager.broadcast(json.dumps(log_entry))

@app.post("/api/test/start")
async def start_test(config: TestConfig, background_tasks: BackgroundTasks):
    global active_agent
    if active_agent and active_agent.running:
        return {"status": "error", "message": "Test already running"}
    
    if not os.path.exists(config.filePath) and "dummy" not in config.filePath.lower() and "test" not in config.filePath.lower():
         return {"status": "error", "message": f"File not found: {config.filePath}"}

    try:
        active_agent = AgentCore(callback=broadcast_log)
    except Exception as e:
        return {"status": "error", "message": f"Failed to initialize agent: {str(e)}"}

    background_tasks.add_task(active_agent.run, config)
    return {"status": "success", "message": "Test started"}

@app.post("/api/test/stop")
async def stop_test():
    global active_agent
    if active_agent:
        active_agent.stop()
        return {"status": "success", "message": "Test stopped"}
    return {"status": "error", "message": "No test running"}

@app.websocket("/ws/logs")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


@app.get('/api/reports')
def list_reports():
    files = sorted(glob.glob('reports/report_*.json'), reverse=True)
    return [os.path.basename(f) for f in files]


@app.get('/api/reports/{name}')
def get_report(name: str):
    path = os.path.join('reports', name)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail='Report not found')
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


@app.get('/api/reports/{name}/summary')
def get_report_summary(name: str):
    # Accept either .json filename or bare name
    if not name.endswith('.json'):
        name_json = f"{name}.json"
    else:
        name_json = name
    txt_name = name_json.replace('.json', '.txt')
    txt_path = os.path.join('reports', txt_name)
    if os.path.exists(txt_path):
        return FileResponse(txt_path, media_type='text/plain', filename=os.path.basename(txt_path))
    raise HTTPException(status_code=404, detail='Summary not found')

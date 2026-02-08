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

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from services.vbox import VBoxController
import subprocess
import sys
import os
import logging
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="One Sigma Controller")

from fastapi.staticfiles import StaticFiles

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development; restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

vbox = VBoxController(use_mock=True) # Default to mock for now
agent_process: Optional[subprocess.Popen] = None

# Serve agent output (screenshots, reports)
# Ensure directory exists
agent_output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "agent", "agent_output")
os.makedirs(agent_output_dir, exist_ok=True)
app.mount("/output", StaticFiles(directory=agent_output_dir), name="output")

@app.get("/")
async def root():
    return {"message": "One Sigma Controller is running"}

@app.post("/agent/start")
def start_agent(persona: str = "default", api_key: Optional[str] = None):
    global agent_process
    if agent_process and agent_process.poll() is None:
        raise HTTPException(status_code=400, detail="Agent is already running")
    
    # Run agent as a subprocess
    try:
        # Assuming agent.py is in the sibling directory 'agent'
        # Get absolute path to agent.py
        current_dir = os.path.dirname(os.path.abspath(__file__))
        agent_script = os.path.join(os.path.dirname(current_dir), "agent", "agent.py")
        
        logger.info(f"Starting agent from: {agent_script}")
        
        # Prepare environment
        env = os.environ.copy()
        if api_key:
            env["GOOGLE_API_KEY"] = api_key
        
        agent_process = subprocess.Popen(
            [sys.executable, "-u", agent_script],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=os.path.dirname(agent_script), # Run in agent dir
            env=env
        )
        return {"status": "started", "pid": agent_process.pid}
    except Exception as e:
        logger.error(f"Failed to start agent: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agent/stop")
def stop_agent():
    global agent_process
    if agent_process and agent_process.poll() is None:
        agent_process.terminate()
        try:
            agent_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            agent_process.kill()
        agent_process = None
        return {"status": "stopped"}
    return {"status": "not running"}

@app.get("/agent/status")
def get_agent_status():
    global agent_process
    running = agent_process is not None and agent_process.poll() is None
    return {"running": running}

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/vms")
async def list_vms():
    return {"vms": vbox.list_vms()}

@app.post("/vms/{vm_name}/start")
async def start_vm(vm_name: str):
    try:
        vbox.start_vm(vm_name)
        return {"status": "started", "vm": vm_name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/vms/{vm_name}/stop")
async def stop_vm(vm_name: str):
    try:
        vbox.stop_vm(vm_name)
        return {"status": "stopped", "vm": vm_name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

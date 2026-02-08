from pydantic import BaseModel
from typing import Optional

class TestConfig(BaseModel):
    filePath: str
    agentType: str

class LogMessage(BaseModel):
    timestamp: str
    type: str  # 'info', 'action', 'thought', 'error'
    content: str

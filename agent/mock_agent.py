import time
import random
import asyncio
from datetime import datetime

class MockAgent:
    def __init__(self, callback):
        self.callback = callback
        self.running = False

    async def run(self, config):
        self.running = True
        steps = [
            ("info", f"Starting test for {config.filePath} with {config.agentType} agent..."),
            ("thought", "Analyzing main window structure..."),
            ("action", "identified 'Submit' button at (400, 300)"),
            ("thought", "Checking for input fields..."),
            ("action", "Clicked 'Username' field"),
            ("thought", "Typing credentials..."),
            ("action", "Typed 'admin'"),
            ("thought", "Waiting for response..."),
            ("info", "Test completed successfully."),
        ]

        for type_, content in steps:
            if not self.running:
                break
            
            timestamp = datetime.now().strftime("[%H:%M:%S]")
            log_entry = {
                "timestamp": timestamp,
                "type": type_,
                "content": content
            }
            
            await self.callback(log_entry)
            await asyncio.sleep(random.uniform(1, 3))

    def stop(self):
        self.running = False

import asyncio
import subprocess
import os
from datetime import datetime
from .vision import Vision
from .actions import Hands
from .llm import Brain

class AgentCore:
    def __init__(self, callback):
        self.callback = callback
        self.running = False
        self.vision = Vision()
        self.hands = Hands()
        self.brain = Brain()
        self.process = None

    async def log(self, type_, content):
        timestamp = datetime.now().strftime("[%H:%M:%S]")
        log_entry = {
            "timestamp": timestamp,
            "type": type_,
            "content": content
        }
        await self.callback(log_entry)

    async def run(self, config):
        self.running = True
        
        # 1. Start the application
        file_path = config.filePath
        if not os.path.exists(file_path):
             await self.log("error", f"File not found: {file_path}")
             # We might continue in mock mode if file missing, or stop?
             # For now, let's try to continue for demo purposes if path is dummy
             if "dummy" not in file_path.lower() and "test" not in file_path.lower():
                 return

        await self.log("info", f"Launching {file_path}...")
        try:
            # Non-blocking start
            self.process = subprocess.Popen(file_path)
            await asyncio.sleep(2) # Wait for app to open
        except Exception as e:
            await self.log("error", f"Failed to launch app: {e}")
            # Continue anyway for the sake of the loop (e.g. maybe it's already open)

        step_count = 0
        max_steps = 10 # Safety limit for now

        while self.running and step_count < max_steps:
            step_count += 1
            
            # 2. Capture Screen
            # await self.log("info", "Capturing screen...")
            image = self.vision.capture()
            
            # 3. Think
            await self.log("info", "Analyzing screen...")
            decision = self.brain.decide(image)
            
            if decision.get("action") == "error":
                await self.log("error", f"Brain error: {decision.get('reason')}")
                break

            thought = decision.get("thought", "No thought provided")
            await self.log("thought", thought)
            
            action_type = decision.get("action")
            
            # 4. Act
            if action_type == "click":
                coords = decision.get("coordinates")
                if coords and len(coords) == 2:
                    await self.log("action", f"Clicking at {coords}")
                    self.hands.click(coords[0], coords[1])
                else:
                    await self.log("error", "Invalid coordinates for click")
            
            elif action_type == "type":
                text = decision.get("text")
                if text:
                    await self.log("action", f"Typing '{text}'")
                    self.hands.type_text(text)
            
            elif action_type == "done":
                await self.log("info", "Agent decided to finish test.")
                break
            
            elif action_type == "wait":
                await self.log("action", "Waiting...")
                await asyncio.sleep(2)

            await asyncio.sleep(1) # Pace the agent

        await self.log("info", "Test run finished.")
        self.running = False
        if self.process:
            self.process.terminate()

    def stop(self):
        self.running = False
        if self.process:
            try:
                self.process.terminate()
            except:
                pass

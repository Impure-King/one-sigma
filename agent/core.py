import asyncio
import subprocess
import os
import json
import pyautogui # Need this to get screen size for translation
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
        self.session_history = [] 

    async def log(self, type_, content):
        timestamp = datetime.now().strftime("[%H:%M:%S]")
        log_entry = {
            "timestamp": timestamp,
            "type": type_,
            "content": content
        }
        self.session_history.append(log_entry)
        await self.callback(log_entry)

    async def save_report(self):
        if not os.path.exists("reports"):
            os.makedirs("reports")
        
        filename = f"reports/report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(filename, "w") as f:
                json.dump(self.session_history, f, indent=2)
            await self.log("info", f"Report saved to {filename}")
        except Exception as e:
            await self.log("error", f"Failed to save report: {e}")

    async def perform_action(self, func, *args):
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, func, *args)

    async def run(self, config):
        self.running = True
        self.session_history = [] 
        file_path = config.filePath
        
        # ... (Path handling code remains same) ...
        if not os.path.exists(file_path):
             if not any(os.access(os.path.join(path, file_path), os.X_OK) 
                        for path in os.environ["PATH"].split(os.pathsep)):
                 await self.log("error", f"File or command not found: {file_path}")
                 self.running = False
                 return

        await self.log("info", f"Launching {file_path}...")
        try:
            self.process = subprocess.Popen(file_path)
            await self.log("action", "Waiting for application to stabilize...")
            await asyncio.sleep(3) 
        except Exception as e:
            await self.log("error", f"Failed to launch app: {e}")
            self.running = False
            return

        step_count = 0
        max_steps = 15 

        while self.running and step_count < max_steps:
            step_count += 1
            
            try:
                # 2. Capture Screen
                image = await self.perform_action(self.vision.capture)
                
                # --- NEW: APPLY GRID OVERLAY ---
                image_with_grid = self.vision.overlay_grid(image)
                # -------------------------------

                # 3. Think
                await self.log("info", f"Step {step_count}: Analyzing screen (Grid Mode)...")
                
                # Pass the GRID image to the brain
                decision = await self.perform_action(self.brain.decide, image_with_grid, config.agentType)
                
                if decision.get("action") == "error":
                    await self.log("error", f"Brain error: {decision.get('reason')}")
                    await asyncio.sleep(2)
                    continue

                thought = decision.get("thought", "No thought provided")
                await self.log("thought", thought)
                
                action_type = decision.get("action")
                
                # 4. Act
                if action_type == "click":
                    grid_id = decision.get("grid_id")
                    
                    # Get actual screen dimensions for mapping
                    screen_w, screen_h = pyautogui.size()
                    
                    coords = self.vision.get_grid_coordinates(grid_id, screen_w, screen_h)
                    
                    if coords:
                        await self.log("action", f"Clicking Grid {grid_id} (Approx {coords})")
                        await self.perform_action(self.hands.click, coords[0], coords[1])
                    else:
                        await self.log("error", f"Invalid Grid ID: {grid_id}")
                
                elif action_type == "type":
                    text = decision.get("text")
                    if text:
                        await self.log("action", f"Typing '{text}'")
                        await self.perform_action(self.hands.type_text, text)
                
                elif action_type == "done":
                    await self.log("info", "Agent decided to finish test.")
                    break
                
                elif action_type == "wait":
                    await self.log("action", "Waiting...")
                    await asyncio.sleep(2)

                await asyncio.sleep(1) 

            except Exception as e:
                await self.log("error", f"Runtime error in loop: {e}")
                break

        await self.save_report()
        await self.log("info", "Test run finished.")
        self.running = False
        self.stop()

    def stop(self):
        self.running = False
        if self.process:
            try:
                self.process.terminate()
                self.process = None
            except:
                pass
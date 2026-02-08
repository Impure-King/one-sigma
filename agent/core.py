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
        self.clicked_locations = []  # Track (row, col) tuples of previous clicks 

    async def log(self, type_, content):
        timestamp = datetime.now().strftime("[%H:%M:%S]")
        log_entry = {
            "timestamp": timestamp,
            "type": type_,
            "content": content
        }
        self.session_history.append(log_entry)
        await self.callback(log_entry)

    async def save_report(self, persona="Standard"):
        if not os.path.exists("reports"):
            os.makedirs("reports")

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        json_filename = f"reports/report_{timestamp}.json"
        txt_filename = f"reports/report_{timestamp}.txt"
        try:
            with open(json_filename, "w") as f:
                json.dump(self.session_history, f, indent=2)
            await self.log("info", f"Report saved to {json_filename}")

            # Generate natural-language summary in the requested persona
            try:
                summary = self.brain.summarize(self.session_history, persona=persona)
            except Exception as e:
                summary = f"Failed to generate summary: {e}\n\nFallback raw log:\n" + "\n".join([f"{h['timestamp']} {h['type']}: {h['content']}" for h in self.session_history])

            # Save textual summary
            try:
                with open(txt_filename, "w", encoding="utf-8") as f:
                    f.write(summary)
                await self.log("info", f"Text summary saved to {txt_filename}")
            except Exception as e:
                await self.log("error", f"Failed to save text summary: {e}")

            return json_filename, txt_filename
        except Exception as e:
            await self.log("error", f"Failed to save report: {e}")
            return None, None

    async def perform_action(self, func, *args):
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, func, *args)

    async def run(self, config):
        self.running = True
        self.session_history = [] 
        self.clicked_locations = []  # Reset clicks for new session
        file_path = config.filePath
        
        # Create session directory for saving images
        session_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        session_dir = os.path.join("session_images", session_timestamp)
        
        if not os.path.exists(session_dir):
            os.makedirs(session_dir)
        
        await self.log("info", f"Session images will be saved to: {session_dir}")
        
        # Try to launch the executable
        await self.log("info", f"Launching {file_path}...")
        try:
            # Configure startup info to show the window normally (not minimized) on Windows
            startup_info = subprocess.STARTUPINFO()
            startup_info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startup_info.wShowWindow = 1  # SW_SHOWNORMAL
            
            self.process = subprocess.Popen(file_path, shell=True, startupinfo=startup_info)
            await self.log("action", "Application launched. Waiting for it to stabilize...")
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
                # 2. Capture Screen (on main thread - mss is NOT thread-safe)
                image = self.vision.capture()
                
                # --- APPLY GRID OVERLAY & SAVE (all on main thread) ---
                image_with_grid = self.vision.overlay_grid(image, self.clicked_locations)
                self.vision.save_grid_image(image_with_grid, session_dir, step_count)
                # -------------------------------

                # 3. Think
                await self.log("info", f"Step {step_count}: Analyzing screen (Grid Mode)...")
                
                # Pass the GRID image to the brain (now async, no executor needed)
                decision = await self.brain.decide(image_with_grid, config.agentType)
                
                if decision.get("action") == "error":
                    await self.log("error", f"Brain error: {decision.get('reason')}")
                    await asyncio.sleep(2)
                    continue

                thought = decision.get("thought", "No thought provided")
                await self.log("thought", thought)
                
                action_type = decision.get("action")
                
                # 4. Act
                if action_type == "click":
                    row = decision.get("row")
                    col = decision.get("col")
                    
                    # Use actual image dimensions for accurate coordinate conversion
                    # (not pyautogui.size() which can differ due to DPI scaling or multi-monitor setups)
                    screen_w, screen_h = image.size  # Get dimensions from actual captured image
                    
                    coords = self.vision.get_grid_coordinates(row, col, screen_w, screen_h)
                    
                    if coords:
                        await self.log("action", f"Clicking Grid [{row}, {col}] at pixel {coords}")
                        await self.perform_action(self.hands.click, coords[0], coords[1])
                        # Add to memory
                        self.brain.add_to_memory(step_count, "click", thought, f"[{row}, {col}]")
                        # Track this click location for visualization
                        self.clicked_locations.append((row, col))
                    else:
                        await self.log("error", f"Invalid Grid Coordinates: Row {row}, Col {col}")
                
                elif action_type == "type":
                    text = decision.get("text")
                    if text:
                        await self.log("action", f"Typing '{text}'")
                        await self.perform_action(self.hands.type_text, text)
                        # Add to memory
                        self.brain.add_to_memory(step_count, "type", thought, f"text: '{text}'")
                
                elif action_type == "done":
                    await self.log("info", "Agent decided to finish test.")
                    break
                
                elif action_type == "wait":
                    await self.log("action", "Waiting...")
                    await asyncio.sleep(1)
                    # Add to memory
                    self.brain.add_to_memory(step_count, "wait", thought, "")

                await asyncio.sleep(0.5) 

            except Exception as e:
                await self.log("error", f"Runtime error in loop: {e}")
                break

        await self.save_report(config.agentType)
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
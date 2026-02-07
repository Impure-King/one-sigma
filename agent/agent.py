import logging
import time
import os
import datetime
import sys
import json
from typing import Optional, Dict, List
import google.generativeai as genai

# Add parent directory to path to import backend services if needed
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from persona import Persona, load_persona
from backend.services.report import ReportGenerator

# Try importing automation tools, fallback to mocks if headless
try:
    import mss
    import pyautogui
    # Simple check to see if we have a display
    if os.environ.get('DISPLAY') is None and os.name == 'posix':
        raise OSError("No DISPLAY environment variable")
    HAS_DISPLAY = True
except (ImportError, OSError) as e:
    logger = logging.getLogger(__name__)
    logger.warning(f"Display tools not available ({e}). Running in headless/mock mode.")
    HAS_DISPLAY = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OneSigmaAgent:
    def __init__(self, persona_name_or_path: str = "default", output_dir: str = "agent_output", max_steps: int = 50):
        self.persona = load_persona(persona_name_or_path)
        self.output_dir = output_dir
        self.running = False
        self.step_count = 0
        self.max_steps = max_steps
        self.logs: List[Dict] = []
        
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "screenshots"), exist_ok=True)
        
        self.reporter = ReportGenerator(self.output_dir)
        
        logger.info(f"Agent initialized with persona: {self.persona.name}")

    def start(self):
        """Starts the agent loop."""
        self.running = True
        logger.info("Agent starting...")
        self.run_loop()

    def stop(self):
        """Stops the agent loop and generates report."""
        self.running = False
        logger.info("Agent stopping...")
        self.generate_report()

    def generate_report(self):
        """Generates the final report."""
        if self.logs:
            report_path = self.reporter.generate_report(self.logs, self.persona.name)
            logger.info(f"Report saved to: {report_path}")
        else:
            logger.warning("No logs to generate report.")

    def _perceive(self) -> str:
        """Captures the current state (screenshot). returns path to screenshot."""
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"step_{self.step_count}_{timestamp}.png"
        filepath = os.path.join(self.output_dir, "screenshots", filename)
        
        if HAS_DISPLAY:
            try:
                with mss.mss() as sct:
                    sct.shot(mon=-1, output=filepath)
            except Exception as e:
                logger.error(f"Screenshot failed: {e}")
                self._mock_screenshot(filepath)
        else:
            self._mock_screenshot(filepath)
            
        return filepath

    def _mock_screenshot(self, filepath: str):
        """Creates a dummy screenshot file."""
        with open(filepath, "w") as f:
            f.write("MOCK SCREENSHOT DATA")
        logger.info(f"Created mock screenshot: {filepath}")

    def _decide(self, screenshot_path: str) -> Dict:
        """Decides next action based on perception and persona using Gemini API."""
        logger.info(f"Thinking about {screenshot_path} with persona {self.persona.name}...")
        
        # Simulate think time based on patience
        think_time = max(0.5, (10 - self.persona.patience) * 0.2)
        time.sleep(think_time)

        try:
            # 1. Upload screenshot
            # Note: For production, we should manage file uploads better (caching/deleting)
            # cookie_picture = {'mime_type': 'image/png', 'data': pathlib.Path('cookie.png').read_bytes()}
            # But here we use the File API if available or just assume we can pass image data if using a library version that supports it.
            # google-generativeai supports passing Pillow images or paths directly in some versions.
            
            # Let's try passing the PIL image directly if possible, or upload.
            # Using the File API is effectively what we need for multimodal.
            
            # We need to construct the prompt
            system_prompt = self.persona.to_system_prompt()
            user_prompt = "Here is the current screen. Based on your persona and the goal 'Explore the application', what is the next action? Return JSON with {action, target, reasoning}."
            
            # Call Gemini
            # Check for API Key
            api_key = os.environ.get("GOOGLE_API_KEY")
            if not api_key:
                 logger.warning("GOOGLE_API_KEY not found. Falling back to mock decision.")
                 return self._mock_decision()

            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            # Uploading file
            sample_file = genai.upload_file(path=screenshot_path, display_name="Screenshot")
            
            response = model.generate_content([system_prompt, user_prompt, sample_file])
            
            # Clean up JSON if md block is present
            text = response.text
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]
                
            decision = json.loads(text)
            return decision

        except Exception as e:
            logger.error(f"Gemini API call failed: {e}")
            return self._mock_decision()

    def _mock_decision(self):
        """Fallback mock decision."""
        return {
            "action": "click",
            "target": (100, 200),
            "reasoning": "Fallback: I see a button ensuring the goal is met."
        }

    def _act(self, decision: Dict, screenshot_path: str):
        """Executes the decided action."""
        action = decision.get("action")
        target = decision.get("target")
        reasoning = decision.get("reasoning")
        
        logger.info(f"ACTION: {action} at {target}. Reason: {reasoning}")
        
        # Log the step
        self.logs.append({
            "step": self.step_count,
            "action": f"{action} at {target}",
            "reasoning": reasoning,
            "screenshot": screenshot_path,
            "timestamp": datetime.datetime.now().isoformat()
        })
        
        if HAS_DISPLAY:
             # Be careful with actual input injection
             pass

    def run_loop(self):
        """Main perception-action loop."""
        while self.running and self.step_count < self.max_steps:
            self.step_count += 1
            logger.info(f"--- Step {self.step_count}/{self.max_steps} ---")
            
            # 1. Perceive
            screenshot_path = self._perceive()
            
            # 2. Decide
            decision = self._decide(screenshot_path)
            
            # 3. Act
            self._act(decision, screenshot_path)
            
            # 4. Wait
            time.sleep(2) # meticulous pacing
        
        if self.step_count >= self.max_steps:
            logger.info("Max steps reached. Stopping agent.")
            self.stop()

if __name__ == "__main__":
    # Example usage
    agent = OneSigmaAgent("default")
    try:
        agent.start()
    except KeyboardInterrupt:
        agent.stop()

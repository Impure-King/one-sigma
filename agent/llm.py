import os
import json
import base64
import io
import asyncio
from openai import AsyncOpenAI
from .config import get_api_key, get_model_name

class Brain:
    def __init__(self):
        self.api_key = get_api_key()
        self.model_name = get_model_name()
        self.memory = []  # Store recent actions for context

    def add_to_memory(self, step_num, action, thought, details=""):
        """Add an action to memory for context in future decisions."""
        self.memory.append({
            "step": step_num,
            "thought": thought,
            "action": action,
            "details": details
        })
        # Keep only last 10 actions in memory
        if len(self.memory) > 10:
            self.memory.pop(0)

    def _image_to_base64(self, image):
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        return base64.b64encode(buffered.getvalue()).decode('utf-8')

    async def decide(self, image_input, agent_type="Default", context=""):
        if not self.api_key:
            return {"action": "error", "reason": "No API Key"}

        # Use AsyncOpenAI for async operations (no thread-local issues)
        client = AsyncOpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.api_key,
        )

        base64_image = self._image_to_base64(image_input)

        # PERSON LOGIC
        persona_instruction = ""
        if agent_type == "Power User":
            persona_instruction = "You are a Power User. You prefer keyboard shortcuts, move quickly, and test advanced features."
        elif agent_type == "Senior":
            persona_instruction = "You are a novice computer user. You act slowly, read everything carefully, and might make mistakes."
        else:
            persona_instruction = "You are a standard user exploring the application."

        # UPDATED PROMPT FOR COORDINATE GRID METHOD
        system_prompt = f"""
        You are an AI QA agent testing a Windows application.
        {persona_instruction}
        
        Analyze the provided screenshot. It has a red 60x40 coordinate grid overlay.
        The horizontal axis (columns) is labeled 1-60 from left to right.
        The vertical axis (rows) is labeled 1-40 from top to bottom.
        
        YELLOW HIGHLIGHTED CELLS: These mark the locations you have already clicked.
        Use these highlights to avoid clicking the same place twice and to understand where you've explored.
        
        Your goal is to explore the application and test its features.
        Focus on interacting with the main interface and avoiding repetitive clicks.
        
        To click something, identify the row and column coordinates where the element is located.
        If an element spans multiple cells, click the cell that best represents its center.
        If an element contains text or a number attempt to click the cell that best corresponds to the text
        For example, to click something in the top-left area, you might use row=2, col=3.

        YOUR MEMORY OF RECENT ACTIONS:
        """
        
        # Add memory of recent actions to context
        if self.memory:
            for mem in self.memory:
                system_prompt += f"\nStep {mem['step']}: {mem['action'].upper()} - {mem['thought']}"
                if mem['details']:
                    system_prompt += f" @ {mem['details']}"
        else:
            system_prompt += "\n(Starting fresh - no previous actions yet)"
        
        system_prompt += """
        
        Use your memory AND the yellow highlights to avoid repeating the same clicks and to build a coherent exploration strategy.
        The yellow cells show everywhere you've already clicked. Do NOT click on yellow cells unless absolutely necessary.
        
        Return a valid JSON object (no markdown formatting) with this structure:
        {{
            "thought": "Reasoning for the next step, referencing what you just did and avoided",
            "action": "click" | "type" | "wait" | "done",
            "row": 15,
            "col": 10,
            "text": "text to type"
        }}
        
        Rules:
        - If action is "click", both "row" and "col" are REQUIRED.
        - If action is "type", "text" is REQUIRED.
        - "row" must be an integer between 1 and 40.
        - "col" must be an integer between 1 and 60.
        - For "type" action, you can use special key commands in the text:
          {enter}, {tab}, {backspace}, {delete}, {space}, {escape}, {up}, {down}, {left}, {right}
          Example: "hello{enter}" types "hello" then presses Enter.
        """

        user_content = f"{context}\nAnalyze this screen state."

        try:
            response = await client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "system", 
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": user_content},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                response_format={"type": "json_object"} 
            )
            
            content = response.choices[0].message.content
            # Cleanup in case of markdown leakage
            clean_content = content.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_content)

        except Exception as e:
            return {"action": "error", "reason": str(e)}

    def summarize(self, session_history, persona="Standard"):
        """Generate a natural-language report from the session history in the requested persona.
        Falls back to a simple concatenation if no API key is available.
        """
        # If no API key, return a simple summary
        if not self.api_key:
            lines = [f"{h['timestamp']} - {h['type'].upper()}: {h['content']}" for h in session_history]
            header = f"Report ({persona})\n\n"
            return header + "\n".join(lines)

        # Use sync client for report generation (called outside main event loop)
        try:
            from openai import OpenAI
        except ImportError:
            # Fallback if sync OpenAI is not available
            lines = [f"{h['timestamp']} - {h['type'].upper()}: {h['content']}" for h in session_history]
            return f"Report ({persona})\n\n" + "\n".join(lines)
            
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.api_key,
        )

        # Build a prompt that asks for a concise report in the persona style
        history_text = json.dumps(session_history, indent=2)
        system_prompt = f"You are an assistant that writes succinct QA test reports in the voice of a '{persona}'.\nWrite a clear, human-readable summary of the following test session. Include: what the agent did, notable errors, and recommended next steps. Keep it to ~6-10 sentences.\n\nSession JSON:\n{history_text}\n"

        try:
            resp = client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                ],
            )
            text = resp.choices[0].message.content
            # Ensure it's plain text
            if isinstance(text, dict):
                # sometimes the API may return structured content
                text = json.dumps(text)
            return text.strip()
        except Exception as e:
            # Fallback to simple summary on failure
            lines = [f"{h['timestamp']} - {h['type'].upper()}: {h['content']}" for h in session_history]
            header = f"Report ({persona}) - (generated fallback due to error: {e})\n\n"
            return header + "\n".join(lines)
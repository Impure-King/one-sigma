import os
import json
import base64
import io
from openai import OpenAI
from .config import get_api_key, get_model_name

class Brain:
    def __init__(self):
        self.api_key = get_api_key()
        self.model_name = get_model_name()
        if self.api_key:
            self.client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=self.api_key,
            )
        else:
            self.client = None

    def _image_to_base64(self, image):
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        return base64.b64encode(buffered.getvalue()).decode('utf-8')

    def decide(self, image_input, agent_type="Default", context=""):
        if not self.client:
            return {"action": "error", "reason": "No API Key"}

        base64_image = self._image_to_base64(image_input)

        # PERSONA LOGIC
        persona_instruction = ""
        if agent_type == "Power User":
            persona_instruction = "You are a Power User. You prefer keyboard shortcuts, move quickly, and test advanced features."
        elif agent_type == "Senior":
            persona_instruction = "You are a novice computer user. You act slowly, read everything carefully, and might make mistakes."
        else:
            persona_instruction = "You are a standard user exploring the application."

        # UPDATED PROMPT FOR GRID METHOD
        system_prompt = f"""
        You are an AI QA agent testing a Windows application.
        {persona_instruction}
        
        Analyze the provided screenshot. It has a red 20x20 grid overlay with numbers (1-400).
        Your goal is to explore the application or perform the next logical step.
        
        To click something, identify the Grid ID number that contains the center of the element.
        
        Return a valid JSON object (no markdown formatting) with this structure:
        {{
            "thought": "Reasoning for the next step",
            "action": "click" | "type" | "wait" | "done",
            "grid_id": 42, 
            "text": "text to type"
        }}
        
        Rules:
        - If action is "click", "grid_id" is REQUIRED.
        - If action is "type", "text" is REQUIRED.
        - "grid_id" must be an integer between 1 and 400.
        """

        user_content = f"{context}\nAnalyze this screen state."

        try:
            response = self.client.chat.completions.create(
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
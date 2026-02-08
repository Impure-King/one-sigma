from google.generativeai.generative_models import GenerativeModel
from .config import get_api_key
import json
import os

class Brain:
    def __init__(self):
        api_key = get_api_key()
        if api_key:
            os.environ['GOOGLE_API_KEY'] = api_key
            self.model = GenerativeModel('gemini-2.5-flash-lite')
        else:
            self.model = None

    def decide(self, image_input, context=""):
        if not self.model:
            return {"action": "error", "reason": "No API Key"}

        prompt = f"""
        You are an AI QA agent testing a Windows application on a 1920 by 1200 screen.
        Analyze the provided screenshot.
        {context}
        
        Your goal is to explore the application or perform the next logical step.
        
        Return a JSON object with the following structure:
        {{
            "thought": "Your reasoning for the next step",
            "action": "click" | "type" | "wait" | "done",
            "coordinates": [x, y] (only for click),
            "text": "text to type" (only for type)
        }}
        
        IMPORTANT: Return ONLY valid JSON. Do not write markdown blocks.
        """

        try:
            response = self.model.generate_content([prompt, image_input])
            text_response = response.text.replace("```json", "").replace("```", "").strip()
            return json.loads(text_response)
        except Exception as e:
            return {"action": "error", "reason": str(e)}

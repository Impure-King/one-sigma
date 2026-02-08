import os
from dotenv import load_dotenv

load_dotenv()

def get_api_key():
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("Warning: OPENROUTER_API_KEY not found in environment variables.")
        return None
    return api_key

def get_model_name():
    # Default to a cost-effective vision model supported by OpenRouter
    return os.environ.get("OPENROUTER_MODEL", "google/gemini-2.0-flash-lite-preview-02-05:free")
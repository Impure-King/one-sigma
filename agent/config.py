import os
from dotenv import load_dotenv

def get_api_key():
    load_dotenv()
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        # Fallback for dev/testing if needed, or raise error
        print("Warning: GOOGLE_API_KEY not found in environment variables.")
        return None
    return api_key

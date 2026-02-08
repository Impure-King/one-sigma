import google.generativeai as genai
import os

api_key = os.environ.get('GOOGLE_API_KEY')
if not api_key:
    api_key = "AIzaSyBkzYcaZNnO85WJFmlyIp8_qsCKyIwDQq0"
    os.environ['GOOGLE_API_KEY'] = api_key

print(f'Using API Key: {bool(api_key)}\n')

try:
    genai.configure(api_key=api_key)
    models = list(genai.list_models())
    print(f'Total models: {len(models)}\n')
    print('Available models that support generateContent:')
    for m in models:
        if 'generateContent' in m.supported_generation_methods:
            print(f'  - {m.name}')
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()

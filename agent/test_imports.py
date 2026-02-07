import sys
import os

print(f"Current working directory: {os.getcwd()}")
print(f"Initial sys.path: {sys.path}")

# Add parent directory
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(parent_dir)
print(f"Updated sys.path: {sys.path}")

try:
    import backend
    print("Successfully imported backend")
except Exception as e:
    print(f"Failed to import backend: {e}")

try:
    from backend.services.report import ReportGenerator
    print("Successfully imported ReportGenerator")
except Exception as e:
    print(f"Failed to import ReportGenerator: {e}")

try:
    import mss
    print("Successfully imported mss")
except Exception as e:
    print(f"Failed to import mss: {e}")

try:
    import pyautogui
    print("Successfully imported pyautogui")
except Exception as e:
    print(f"Failed to import pyautogui: {e}")

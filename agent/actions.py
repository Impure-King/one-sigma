import pyautogui
import time

# Fail-safe: moving mouse to upper-left corner will abort script
pyautogui.FAILSAFE = True

class Hands:
    def __init__(self):
        pass

    def click(self, x, y):
        try:
            pyautogui.click(x, y)
            return True
        except Exception as e:
            print(f"Error clicking at {x}, {y}: {e}")
            return False

    def type_text(self, text):
        try:
            pyautogui.write(text, interval=0.1)
            return True
        except Exception as e:
            print(f"Error typing text: {e}")
            return False

    def press_key(self, key):
        try:
            pyautogui.press(key)
            return True
        except Exception as e:
            print(f"Error pressing key {key}: {e}")
            return False

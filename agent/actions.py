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
            # Handle special key commands in text like {enter}, {tab}, {backspace}, etc.
            i = 0
            while i < len(text):
                if text[i] == '{' and '}' in text[i:]:
                    close_idx = text.index('}', i)
                    key_command = text[i+1:close_idx].lower()
                    # Map common key names
                    key_map = {
                        'enter': 'return',
                        'tab': 'tab',
                        'backspace': 'backspace',
                        'delete': 'delete',
                        'space': 'space',
                        'shift': 'shift',
                        'ctrl': 'ctrl',
                        'alt': 'alt',
                        'escape': 'escape',
                        'up': 'up',
                        'down': 'down',
                        'left': 'left',
                        'right': 'right'
                    }
                    if key_command in key_map:
                        pyautogui.press(key_map[key_command])
                        time.sleep(0.1)
                    i = close_idx + 1
                else:
                    pyautogui.write(text[i], interval=0.1)
                    i += 1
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

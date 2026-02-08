import mss
import mss.tools
from PIL import Image
import numpy as np

class Vision:
    def __init__(self):
        self.sct = mss.mss()

    def capture(self):
        # Capture the first monitor
        monitor = self.sct.monitors[1]
        sct_img = self.sct.grab(monitor)
        
        # Convert to PIL Image
        img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
        return img

    def save_snapshot(self, filename="snapshot.png"):
        monitor = self.sct.monitors[1]
        output = filename
        sct_img = self.sct.grab(monitor)
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=output)
        return output

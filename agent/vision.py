import mss
import mss.tools
from PIL import Image, ImageDraw, ImageFont #
import numpy as np
import math

class Vision:
    def __init__(self):
        self.sct = mss.mss()
        # Define grid size
        self.grid_rows = 20
        self.grid_cols = 20

    def capture(self):
        # MONITOR FIX: Default to primary
        if len(self.sct.monitors) > 1:
            monitor = self.sct.monitors[1]
        else:
            monitor = self.sct.monitors[0]
        
        sct_img = self.sct.grab(monitor)
        img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
        return img

    def overlay_grid(self, image):
        """Draws a 20x20 grid with numbers on the image."""
        img_with_grid = image.copy()
        draw = ImageDraw.Draw(img_with_grid)
        width, height = img_with_grid.size
        
        cell_w = width / self.grid_cols
        cell_h = height / self.grid_rows

        # Load a font (fallback to default if necessary)
        try:
            # Try to load a generic readable font, or default
            font = ImageFont.truetype("arial.ttf", 20)
        except IOError:
            font = ImageFont.load_default()

        # Draw lines and numbers
        for i in range(1, 401): # 1 to 400
            # Calculate row/col (0-indexed)
            row = (i - 1) // self.grid_cols
            col = (i - 1) % self.grid_cols
            
            x_min = col * cell_w
            y_min = row * cell_h
            x_max = x_min + cell_w
            y_max = y_min + cell_h
            
            # Draw red rect border
            draw.rectangle([x_min, y_min, x_max, y_max], outline="red", width=2)
            
            # Draw number in center
            center_x = x_min + (cell_w / 2)
            center_y = y_min + (cell_h / 2)
            
            # Draw white text with black outline for visibility
            text = str(i)
            # Basic text positioning (centering might be rough with default font but functional)
            draw.text((center_x - 5, center_y - 10), text, fill="white", stroke_fill="black", stroke_width=1, font=font)

        return img_with_grid

    def get_grid_coordinates(self, grid_id, screen_w, screen_h):
        """Converts a grid ID (1-400) to pixel (x, y) coordinates."""
        if not (1 <= grid_id <= 400):
            return None
            
        row = (grid_id - 1) // self.grid_cols
        col = (grid_id - 1) % self.grid_cols
        
        cell_w = screen_w / self.grid_cols
        cell_h = screen_h / self.grid_rows
        
        x = int((col * cell_w) + (cell_w / 2))
        y = int((row * cell_h) + (cell_h / 2))
        
        return (x, y)

    def save_snapshot(self, filename="snapshot.png"):
        monitor = self.sct.monitors[1] if len(self.sct.monitors) > 1 else self.sct.monitors[0]
        output = filename
        sct_img = self.sct.grab(monitor)
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=output)
        return output
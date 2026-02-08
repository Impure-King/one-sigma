import mss
import mss.tools
from PIL import Image, ImageDraw, ImageFont #
import numpy as np
import math
import os
try:
    import pyautogui
except Exception:
    pyautogui = None
from datetime import datetime

class Vision:
    def __init__(self):
        self.sct = mss.mss()
        # Define grid size
        self.grid_rows = 40
        self.grid_cols = 60

    def capture(self):
        # MONITOR FIX: Default to primary
        if len(self.sct.monitors) > 1:
            monitor = self.sct.monitors[1]
        else:
            monitor = self.sct.monitors[0]
        
        sct_img = self.sct.grab(monitor)
        img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
        # Remember the monitor origin so we can translate image-relative
        # coordinates to absolute screen coordinates for clicking.
        try:
            # monitor is a dict-like with 'left' and 'top' keys
            self.last_monitor_left = monitor.get("left", 0)
            self.last_monitor_top = monitor.get("top", 0)
        except Exception:
            self.last_monitor_left = 0
            self.last_monitor_top = 0
        return img

    def overlay_grid(self, image, previous_clicks=None):
        """Draws a coordinate grid with axis labels. Font size scales with cell size for readability.
        Highlights previous clicked locations in yellow."""
        if previous_clicks is None:
            previous_clicks = []
            
        img_with_grid = image.copy()
        draw = ImageDraw.Draw(img_with_grid)
        width, height = img_with_grid.size
        
        cell_w = width / self.grid_cols
        cell_h = height / self.grid_rows

        # Choose font size based on cell dimensions to keep labels readable
        est_font_size = max(10, min(35, int(min(cell_w, cell_h) * 0.7)))
        try:
            font = ImageFont.truetype("arial.ttf", est_font_size)
        except IOError:
            font = ImageFont.load_default()

        stroke_w = 2

        # First, highlight previous click locations in yellow with an orange border
        for row, col in previous_clicks:
            if 1 <= row <= self.grid_rows and 1 <= col <= self.grid_cols:
                x_min = (col - 1) * cell_w
                y_min = (row - 1) * cell_h
                x_max = x_min + cell_w
                y_max = y_min + cell_h
                # Draw yellow filled rectangle for previous clicks
                draw.rectangle([x_min, y_min, x_max, y_max], fill="yellow", outline="orange", width=3)

        # Draw vertical lines and column labels
        for col in range(self.grid_cols + 1):
            x = col * cell_w
            draw.line([(x, 0), (x, height)], fill="red", width=1)

            # Label columns at the top (1..cols)
            if col < self.grid_cols:
                label = str(col + 1)
                # center label within the cell - compute text size robustly
                try:
                    bbox = draw.textbbox((0, 0), label, font=font)
                    label_w = bbox[2] - bbox[0]
                    label_h = bbox[3] - bbox[1]
                except Exception:
                    try:
                        label_w, label_h = font.getsize(label)
                    except Exception:
                        label_w = int(len(label) * est_font_size * 0.6)
                        label_h = est_font_size
                label_x = int(col * cell_w + (cell_w / 2) - (label_w / 2))
                label_y = max(2, int((cell_h * 0.02)))
                draw.text((label_x, label_y), label, fill="white", stroke_fill="black", stroke_width=stroke_w, font=font)

        # Draw horizontal lines and row labels
        for row in range(self.grid_rows + 1):
            y = row * cell_h
            draw.line([(0, y), (width, y)], fill="red", width=1)

            # Label rows on the left (1..rows)
            if row < self.grid_rows:
                label = str(row + 1)
                try:
                    bbox = draw.textbbox((0, 0), label, font=font)
                    label_w = bbox[2] - bbox[0]
                    label_h = bbox[3] - bbox[1]
                except Exception:
                    try:
                        label_w, label_h = font.getsize(label)
                    except Exception:
                        label_w = int(len(label) * est_font_size * 0.6)
                        label_h = est_font_size
                label_x = max(2, int(cell_w * 0.02))
                label_y = int(row * cell_h + (cell_h / 2) - (label_h / 2))
                draw.text((label_x, label_y), label, fill="white", stroke_fill="black", stroke_width=stroke_w, font=font)

        return img_with_grid

    def get_grid_coordinates(self, row, col, screen_w, screen_h):
        """Converts grid coordinates (row, col) where row is 1-40 and col is 1-60 to pixel (x, y) coordinates."""
        if not (1 <= row <= 40 and 1 <= col <= 60):
            return None
            
        cell_w = screen_w / self.grid_cols
        cell_h = screen_h / self.grid_rows
        
        # Convert 1-indexed to 0-indexed and find center of cell
        x = int(((col - 1) * cell_w) + (cell_w / 2))
        y = int(((row - 1) * cell_h) + (cell_h / 2))
        # If we have a recorded monitor origin from the last capture,
        # translate the image-local coordinates to absolute screen
        # coordinates. PyAutoGUI uses logical (scaled) coordinates on
        # Windows when display scaling is enabled, while mss returns
        # physical pixels. Attempt to convert physical -> logical
        # pixels using a scale factor derived from `pyautogui.size()`.
        left = getattr(self, 'last_monitor_left', 0)
        top = getattr(self, 'last_monitor_top', 0)

        phys_x = x + left
        phys_y = y + top

        if pyautogui:
            try:
                logical_w, logical_h = pyautogui.size()
                # Avoid division by zero
                if screen_w > 0 and screen_h > 0:
                    scale_x = logical_w / float(screen_w)
                    scale_y = logical_h / float(screen_h)
                else:
                    scale_x = scale_y = 1.0

                abs_x = int(phys_x * scale_x)
                abs_y = int(phys_y * scale_y)
                return (abs_x, abs_y)
            except Exception:
                pass

        # Fallback: return physical coordinates if scaling conversion fails
        return (int(phys_x), int(phys_y))

    def save_snapshot(self, filename="snapshot.png"):
        monitor = self.sct.monitors[1] if len(self.sct.monitors) > 1 else self.sct.monitors[0]
        output = filename
        sct_img = self.sct.grab(monitor)
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=output)
        return output

    def save_grid_image(self, image, session_dir, step_number):
        """Saves the grid-overlaid image to the session directory."""
        if not os.path.exists(session_dir):
            os.makedirs(session_dir)
        
        filename = os.path.join(session_dir, f"step_{step_number:02d}_grid.png")
        image.save(filename)
        return filename
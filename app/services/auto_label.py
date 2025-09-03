from PIL import Image, ImageDraw, ImageFont
import numpy as np
from typing import Tuple

class AutoLabeler:
    def __init__(self, font_path: str | None = None, font_size: int = 32, margin: int = 16):
        self.font_path = font_path
        self.font_size = font_size
        self.margin = margin
        try:
            if font_path:
                self.font = ImageFont.truetype(font_path, font_size)
            else:
                self.font = ImageFont.load_default()
        except Exception:
            self.font = ImageFont.load_default()

    def add_label(self, image: Image.Image, text: str) -> Image.Image:
        """Add label to image at automatically chosen free area.

        Strategy:
        1. Downscale to grid, compute brightness variance heatmap.
        2. Find largest area with low variance (likely flat background) near edges preference.
        3. Place semi-transparent rectangle + text.
        """
        if image.mode != 'RGBA':
            img = image.convert('RGBA')
        else:
            img = image.copy()
        draw = ImageDraw.Draw(img, 'RGBA')
        w, h = img.size

        # Estimate text size
        text_box = self.font.getbbox(text)
        tw = text_box[2] - text_box[0]
        th = text_box[3] - text_box[1]
        pad = 12
        box_w = tw + pad * 2
        box_h = th + pad * 2

        grid_size = 32
        arr = np.array(img.convert('L'))
        gh = h // grid_size
        gw = w // grid_size
        small = arr[:gh*grid_size, :gw*grid_size].reshape(gh, grid_size, gw, grid_size).mean(axis=(1,3))
        # Compute local variance via convolution-ish trick
        var_map = self._local_variance(small)
        norm = (var_map - var_map.min()) / (var_map.ptp() + 1e-6)
        # Score: low variance better, edges favored slightly
        yy, xx = np.mgrid[0:gh, 0:gw]
        edge_pref = 1 - 0.15 * ((xx - gw/2)/(gw/2))**2 - 0.15 * ((yy - gh/2)/(gh/2))**2
        score = (1 - norm) * edge_pref

        # Slide window over grid to find best placement
        win_w = max(1, int(round(box_w / grid_size)))
        win_h = max(1, int(round(box_h / grid_size)))
        best = None
        best_score = -1
        for gy in range(0, gh - win_h + 1):
            for gx in range(0, gw - win_w + 1):
                window_score = score[gy:gy+win_h, gx:gx+win_w].mean()
                if window_score > best_score:
                    best_score = window_score
                    best = (gx, gy)
        if best is None:
            # Fallback bottom-left
            x = self.margin
            y = h - box_h - self.margin
        else:
            gx, gy = best
            x = int(gx * grid_size + self.margin)
            y = int(gy * grid_size + self.margin)
            if x + box_w + self.margin > w:
                x = w - box_w - self.margin
            if y + box_h + self.margin > h:
                y = h - box_h - self.margin

        # Draw rectangle
        rect_color = (0, 0, 0, 128)
        draw.rounded_rectangle([x, y, x + box_w, y + box_h], radius=8, fill=rect_color)
        # Text position centered
        tx = x + (box_w - tw) // 2
        ty = y + (box_h - th) // 2 - 2
        draw.text((tx, ty), text, font=self.font, fill=(255, 255, 255, 255))
        return img

    def _local_variance(self, grid: np.ndarray, k: int = 3) -> np.ndarray:
        pad = k//2
        padded = np.pad(grid, pad, mode='edge')
        out = np.zeros_like(grid)
        for y in range(grid.shape[0]):
            for x in range(grid.shape[1]):
                patch = padded[y:y+k, x:x+k]
                out[y, x] = patch.var()
        return out

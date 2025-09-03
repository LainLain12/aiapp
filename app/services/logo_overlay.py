"""Logo overlay service adapted from user-provided script.

Reimplements blank area detection without OpenCV to keep dependencies light.

Algorithm steps:
1. Convert background to grayscale; invert to emphasize darker text/objects.
2. Approximate adaptive threshold using a box blur (local mean) and compare.
3. Slide window of prospective logo size to count dark pixels in threshold map.
4. Choose region with minimum dark pixels below a 5% density threshold.
5. If none suitable, fallback to bottom-right corner.
6. Resize logo to 20% of background width preserving aspect ratio.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple
from PIL import Image, ImageFilter
import numpy as np

@dataclass
class PlacementResult:
    x: int
    y: int
    w: int
    h: int
    blank_ratio: float


class LogoOverlay:
    def __init__(self, max_width_ratio: float = 0.2, blank_threshold: float = 0.05):
        self.max_width_ratio = max_width_ratio
        self.blank_threshold = blank_threshold

    def _adaptive_threshold(self, gray_inv: np.ndarray, radius: int = 12, c: int = 15) -> np.ndarray:
        # Use PIL box blur as local mean approximation
        pil = Image.fromarray(gray_inv, mode='L')
        mean = pil.filter(ImageFilter.BoxBlur(radius))
        mean_arr = np.array(mean, dtype=np.int16)
        thresh = (gray_inv > (mean_arr - c)).astype(np.uint8) * 255
        return thresh

    def find_blank_area(self, bg: Image.Image, logo_size: Tuple[int, int]) -> PlacementResult:
        gray = bg.convert('L')
        gray_arr = np.array(gray, dtype=np.uint8)
        inv = 255 - gray_arr
        thresh = self._adaptive_threshold(inv)
        h, w = gray_arr.shape
        label_w, label_h = logo_size
        stride_y = max(10, label_h // 4)
        stride_x = max(10, label_w // 4)
        best_score = None
        best_pos = None
        total_pixels = label_w * label_h
        for y in range(0, h - label_h, stride_y):
            for x in range(0, w - label_w, stride_x):
                roi = thresh[y:y+label_h, x:x+label_w]
                dark_pixels = np.sum(roi < 128)
                if best_score is None or dark_pixels < best_score:
                    best_score = dark_pixels
                    best_pos = (x, y)
        if best_pos is not None and best_score is not None:
            blank_ratio = 1.0 - (best_score / total_pixels)
            if (best_score / total_pixels) < self.blank_threshold:
                return PlacementResult(best_pos[0], best_pos[1], label_w, label_h, blank_ratio)
        # Fallback bottom-right
        return PlacementResult(w - label_w, h - label_h, label_w, label_h, 0.0)

    def overlay_logo(self, background: Image.Image, logo: Image.Image) -> Image.Image:
        if background.mode != 'RGBA':
            bg = background.convert('RGBA')
        else:
            bg = background.copy()
        logo_rgba = logo.convert('RGBA')
        bg_w, bg_h = bg.size
        # Resize logo
        new_w = int(bg_w * self.max_width_ratio)
        new_h = int(new_w * (logo_rgba.height / logo_rgba.width))
        logo_resized = logo_rgba.resize((new_w, new_h), Image.Resampling.LANCZOS)
        placement = self.find_blank_area(bg, (new_w, new_h))
        bg.paste(logo_resized, (placement.x, placement.y), logo_resized)
        return bg

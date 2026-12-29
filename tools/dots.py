"""Scenes drawn in square dots of one size, 6 pixels each, for phones and wide screens. A make.py gives draw(w, h, night) in dots and depth(w, h); this writes the pictures."""
import pathlib
import numpy as np
from PIL import Image

SIZE, DOT, PEAK = {"tall": (1082, 2342), "wide": (2200, 1400)}, 6, .22
NET = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16      # two colors mixed in a fixed net of dots
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def out(folder, draw, depth):
    """Nothing here stands before the clock, so the front pictures are clear."""
    d = pathlib.Path(folder)
    for name, (w, h) in SIZE.items():
        a, b = -(-w // DOT), -(-h // DOT); x, y = (a * DOT - w) // 2, (b * DOT - h) // 2
        for at in (1, 3):
            Image.fromarray(draw(a, b, at == 3)).resize((a * DOT, b * DOT), 0).crop((x, y, x + w, y + h)).save(d / f"{name}-{at}.webp", lossless=True, method=6)
            Image.new("RGBA", (w, int((PEAK + .27) * h)), (0, 0, 0, 0)).save(d / f"front-{name}-{at}.webp", lossless=True, method=6)
        Image.fromarray(np.uint8(np.clip(depth(a, b), 0, 1) * 255)).resize((207, 448) if name == "tall" else (448, 285), Image.BILINEAR).convert("RGB").save(d / f"depth-{name}.webp", quality=90, method=6)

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


# ---- The same dots in a live wallpaper: 2 units each, which are 6 pixels on a screen 1080 wide
LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!$%&()*+,-/:;<=>?@[]^_{|}~"
key = lambda *k: [[round(a, 4), b] for a, b in k]


def sprite(a, at, hold, off=(0, 0), depth=0., tile=False, moves=()):
    """a: rows of colors as numbers, -1 where nothing is. off in dots."""
    seen = [int(v) for v in np.unique(a) if v >= 0]; name = {v: LETTERS[i] for i, v in enumerate(seen)}; name[-1] = "."
    o = {"kind": "pixels", "depth": depth, "rows": ["".join(name[int(v)] for v in r) for r in a], "colors": {name[v]: "#%06X" % v for v in seen}, "cell": 2, "at": list(at), "off": [2 * v for v in off], "hold": list(hold)}
    return {**o, **({"tile": True} if tile else {}), **({"moves": list(moves)} if moves else {})}


def move(what, every, keys, phase=0., ease="smooth"): return {"what": what, "every": every, "phase": round(phase % 1, 4), "ease": ease, "keys": key(*keys)}


def live(folder, name, layers, ground, loop=24, still=0.):
    import json
    text = json.dumps({"format": 1, "loop": loop, "fps": 30, "clock": 1, "still": still, "ground": {"colors": [ground, ground], "at": [0, 1]}, "layers": layers}, separators=(",", ":")) + "\n"
    (pathlib.Path(folder) / name).write_text(text); print(pathlib.Path(folder).resolve().name, name, len(layers), "layers,", len(text) // 1024, "KB")

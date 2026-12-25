"""Writes live.json: bitmap snow on gray. Run it after changing anything here, then tools/build.py."""
import json, math, pathlib

W = {"x": "#F4F6F9", "o": "#CDD2DA"}
def soft(c): return {"x": c, "o": c}

BIG = ["....x....", ".x..x..x.", "..x.x.x..", "...xox...", "xxxoxoxxx", "...xox...", "..x.x.x..", ".x..x..x.", "....x...."]
STAR = ["..x..", "x.x.x", ".xox.", "x.x.x", "..x.."]
PLUS = [".x.", "xox", ".x."]
DOT = ["xx", "xx"]

def drift(cols, high, waves, light, shade):
    """A bank of snow that repeats: whole waves only, with a dithered edge between light and shade."""
    top = [high - 1 - round(sum(a * (.5 + .5 * math.sin(2 * math.pi * (n * x / cols + p))) for a, n, p in waves)) for x in range(cols)]
    rows = []
    for y in range(high):
        r = ""
        for x in range(cols):
            d = y - top[x]
            r += "." if d < 0 else "a" if d < 2 else "a" if d < 5 and (x + y) % 2 == 0 else "b" if d < 9 else "b" if d < 13 and (x + y) % 2 == 0 else "c"
        rows.append(r)
    rows += ["c" * cols] * 16   # solid snow below, so no gap opens under it on any screen
    return rows, {"a": light, "b": shade, "c": shade}

far, farc = drift(96, 26, [(12, 1, .1), (5, 3, .35)], "#8D929B", "#7D828B")
near, nearc = drift(120, 24, [(9, 1, .6), (5, 2, .1), (2, 5, .3)], "#C3C8D0", "#A6ACB6")

live = {
    "format": 1, "fps": 24, "clock": 0.5, "still": 7,
    "ground": {"colors": ["#4B4F57", "#5C6169", "#6C717A"], "at": [0, 0.55, 1]},
    "layers": [
        {"kind": "fall", "depth": 0.1, "seed": 3, "count": 90, "cell": 1.5, "speed": [12, 18], "sway": [2, 6], "swing": [7, 12], "snap": True, "sprites": [{"rows": DOT, "colors": soft("#7F858E")}, {"rows": PLUS, "colors": soft("#7F858E")}]},
        {"kind": "pixels", "depth": 0.25, "rows": far, "colors": farc, "cell": 3, "at": [0.5, 1], "hold": [0.5, 1], "off": [0, 18], "tile": True},
        {"kind": "fall", "depth": 0.4, "seed": 11, "count": 46, "cell": 2, "speed": [22, 32], "sway": [4, 10], "swing": [6, 10], "snap": True, "sprites": [{"rows": PLUS, "colors": soft("#9BA1AB")}, {"rows": STAR, "colors": soft("#9BA1AB")}]},
        {"kind": "pixels", "depth": 0.6, "rows": near, "colors": nearc, "cell": 3, "at": [0.5, 1], "hold": [0.5, 1], "off": [0, 48], "tile": True},
        {"kind": "fall", "depth": 0.75, "seed": 23, "count": 20, "cell": 3, "speed": [38, 50], "sway": [6, 14], "swing": [5, 9], "snap": True, "sprites": [{"rows": STAR, "colors": W}, {"rows": PLUS, "colors": W}]},
        {"kind": "fall", "depth": 0.95, "seed": 42, "count": 5, "cell": 3.5, "speed": [58, 70], "sway": [8, 18], "swing": [5, 8], "snap": True, "sprites": [{"rows": BIG, "colors": W}]},
    ],
}
pathlib.Path(__file__).with_name("live.json").write_text(json.dumps(live, separators=(",", ":")) + "\n")

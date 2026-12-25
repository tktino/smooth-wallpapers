"""Writes live.json: a pixel city in the rain, with signs that flicker. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

def city(w, h, lo, hi, wide, seed, lit, letters):
    q, g, x = random.Random(seed), Grid(w, h), 0
    while x < w:
        b, tall = min(q.randint(*wide), w - x), q.randint(lo, hi)
        if w - x - b < 6:
            b = w - x
        g.box(x, h - tall, b, tall, "a")
        g.box(x, h - tall, 1, tall, "b")
        if q.random() < 0.5 and b > 8:
            g.box(x + 2, h - tall - 3, b - 5, 3, "a")
        if q.random() < 0.45:
            g.box(x + b // 2, h - tall - 9, 1, 9, "a")
            g.dot(x + b // 2, h - tall - 9, "r")
        every = q.choice((2, 3))
        for j in range(h - tall + 3, h, 3):
            for i in range(x + 2, x + b - 2, every):
                if q.random() < lit:
                    g.dot(i, j, q.choice(letters))
                    if every == 3:
                        g.dot(i + 1, j, g.a[j][i])
        x += b
    return g.rows

def sign(rows, color, at, off, cell, seed, depth):
    """A sign with its own light, which fails now and then."""
    q, t, keys = random.Random(seed), 0.0, [(0, 1)]
    while t < 0.9:
        t += q.uniform(0.02, 0.22)
        keys += [(t, q.choice((0.25, 0.5))), (t + 0.012, 1)]
    keys = [k for k in keys if k[0] < 0.99] + [(1, 1)]
    m = [move("alpha", 11 + seed, *keys, ease="step")]
    return glow(color, 46, 0.07, 4, depth, at, off, m) + [pixels(rows, {"x": color, "o": "#FFFFFF"}, cell, depth, at, off, moves=m)]

BOWL = ["....x..x....", "...x..x.....", "....x..x....", "............", "xxxxxxxxxxxx", ".x........x.", ".x.oooooo.x.", "..x......x..", "...xxxxxx...", "....xxxx...."]
MOON = ["...xxxx.", ".xxx....", "xxx.....", "xxx.....", "xxx.....", ".xxx....", "...xxxx."]
ARROW = ["..x..", "..x..", "..x..", "x.x.x", ".xxx.", "..x.."]
HEART = [".xx.xx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xxx..", "...x..."]
near = city(200, 110, 34, 104, (22, 36), 21, 0.16, "yycp")
water = [r[::-1][::-1] for r in near[::-1]][:34]
layers = [
    *glow("#FF5FA2", 260, 0.05, 6, 0.05, (0.5, 0.62)),
    pixels(city(180, 100, 40, 92, (10, 20), 3, 0.10, "yp"), {"a": "#3B1E5E", "b": "#4B2874", "y": "#B06A9C", "p": "#8A4FB0", "r": "#FF5F7A"}, 2.5, 0.15, (0.5, 0.80), hold=(0.5, 1), tile=True),
    pixels(city(190, 110, 36, 100, (14, 28), 12, 0.16, "yyc"), {"a": "#251444", "b": "#3A2160", "y": "#F0A45E", "c": "#4FA8C8", "r": "#FF5F7A"}, 3, 0.35, (0.4, 0.83), hold=(0.5, 1), tile=True),
    {"kind": "fall", "depth": 0.3, "seed": 8, "count": 70, "cell": 1, "speed": [420, 520], "drift": -60, "sprites": [{"rows": ["x"] * 9, "colors": {"x": "#7C6BB0"}}], "alpha": 0.6},
    pixels(near, {"a": "#120A28", "b": "#2A1748", "y": "#FFC46B", "c": "#5FE0E8", "p": "#FF7FC0", "r": "#FF5F7A"}, 4, 0.62, (0.5, 0.86), hold=(0.5, 1), tile=True),
    *sign(BOWL, "#FF5FA2", (0.5, 0.86), (-92, -120), 5, 3, 0.64), *sign(MOON, "#5FE0E8", (0.5, 0.86), (104, -150), 5, 7, 0.64), *sign(ARROW, "#FFC46B", (0.5, 0.86), (14, -84), 5, 5, 0.64), *sign(HEART, "#FF7F6B", (0.5, 0.86), (226, -110), 5, 9, 0.64),
    path(rect(-2000, 0, 4000, 900), "#150C2E", 0.66, (0.5, 0.86)),
    pixels(water, {"y": "#FFC46B", "c": "#5FE0E8", "p": "#FF7FC0", "b": "#2A1748"}, 4, 0.67, (0.5, 0.865), hold=(0.5, 0), tile=True, alpha=0.32, moves=[move("x", 3, 0, 2, 0, -2, 0)]),
    *[path(rect(-26, 0, 52, 5) + rect(-15, 12, 30, 4) + rect(-20, 24, 40, 4), c, 0.67, (0.5, 0.87), (x, 0), alpha=0.45, moves=[move("x", 2.6, -3, 3, -3, phase=x / 300), move("alpha", 4, 0.5, 1, 0.5, phase=x / 200)]) for x, c in ((-92, "#FF5FA2"), (104, "#5FE0E8"), (14, "#FFC46B"), (226, "#FF7F6B"))],
    {"kind": "fall", "depth": 0.9, "seed": 31, "count": 46, "cell": 1.5, "speed": [560, 720], "drift": -90, "sprites": [{"rows": ["x"] * 13, "colors": {"x": "#C9B8FF"}}], "alpha": 0.55}]
write(__file__, layers, ["#0B0820", "#1F1140", "#4A1D5E", "#8A2F6E"], [0, 0.35, 0.62, 0.86], 24, still=4)

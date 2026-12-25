"""Writes live.json: rooftops and a tower in the first sun. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, q = 24, (0.5, 0.66), random.Random(5)
T = "#8A5A78"
side = lambda s: [(s * x, y) for x, y in ((66, 0), (44, -52), (30, -104), (20, -168), (12, -240), (6, -318))]
legs = poly(side(1) + side(-1)[::-1] + [(-40, 0), (-30, -22), (-14, -40), (0, -46), (14, -40), (30, -22), (40, 0)])
lattice = "".join(poly([(a * w0, y0), (-a * w1, y1)], False) for (w0, y0), (w1, y1) in zip([(44, -56), (38, -80), (31, -106), (26, -132), (22, -158), (17, -188), (14, -214), (11, -240), (9, -268)], [(38, -80), (31, -106), (26, -132), (22, -158), (17, -188), (14, -214), (11, -240), (9, -268), (7, -296)]) for a in (1, -1))
def roofs(seed, w, lo, hi, step):
    """Gray roofs with chimneys and small windows. Repeats."""
    r, wall, roof, win, pot, x = random.Random(seed), "", "", "", "", 0
    while x < w - 10:
        b = min(r.randint(*step), w - x)
        h = r.randint(lo, hi)
        wall += rect(x, -h, b + 0.5, 600); roof += poly([(x, -h), (x + 7, -h - 28), (x + b - 7, -h - 28), (x + b, -h)])
        for i in range(int((b - 14) // 20)):
            cx = x + 16 + i * 20
            win += rect(cx - 4, -h - 21, 8, 13)
            for j in range(4):
                win += rect(cx - 4.5, -h + 12 + j * 32, 9, 18)
        for i in range(r.randint(1, 3)):
            pot += rect(x + r.uniform(8, b - 16), -h - 42, 7, 16)
        x += b
    return wall, roof, win, pot
def row(seed, w, lo, hi, step, y, d, inks, glowing):
    wall, roof, win, pot = roofs(seed, w, lo, hi, step)
    at = (0.3, y)
    return [path(pot, inks[3], d, at, tile=w), path(wall, inks[0], d, at, tile=w), path(roof, inks[1], d, at, tile=w), path(win, inks[2], d, at, tile=w)] + ([path("".join("M" + s for i, s in enumerate(win.split("M")[1:]) if i % 7 == k), "#FFE3A0", d, at, tile=w, moves=[move("alpha", 24, (0, 0), (0.2 + k * 0.1, 0), (0.22 + k * 0.1, 1), (0.7 + k * 0.05, 1), (0.72 + k * 0.05, 0), (1, 0))]) for k in range(3)] if glowing else [])
bird = lambda s: poly([(-13, -7 * s), (-5, 0), (0, 2), (5, 0), (13, -7 * s), (5, 4), (0, 6), (-5, 4)])
flock = [(0, 0), (-26, 14), (-30, -12), (-54, 24), (24, 22)]
layers = [
    path(oval(0, 0, 58), "#FFF3CF", 0.02, (0.76, 0.44)), *glow("#FFF0C8", 200, 0.1, 6, 0.02, (0.76, 0.44), near=0.35),
    *[path(oval(0, 0, 70, 9) + oval(50, -8, 46, 8) + oval(-48, 6, 40, 6), c, 0.04, (0, y), alpha=0.7, tile=t, moves=[move("x", 24, 0, t, ease="line")]) for y, t, c in ((0.12, 420, "#FFE3E0"), (0.24, 340, "#FFD6D0"), (0.33, 480, "#FFE9D6"))],
    path(hills(560, [10, 34, 60, 72, 40, 18]), "#E3A8B4", 0.08, (0.1, 0.62), tile=560), path(oval(0, -80, 9, 12) + rect(-12, -76, 24, 20) + oval(-17, -70, 6, 8) + oval(17, -70, 6, 8), "#F6DCD6", 0.08, (0.1, 0.62), (206, 6)),
    path(legs, T, 0.2, A), path(rect(-34, -108, 68, 7) + rect(-22, -172, 44, 6) + rect(-50, -56, 100, 7) + rect(-1.5, -344, 3, 30) + rect(-8, -322, 16, 6), T, 0.2, A), path(lattice, None, 0.21, A, stroke="#D99AA0", width=1.1, alpha=0.8), path(poly(side(1) + [(0, -318), (0, -46), (14, -40), (30, -22), (40, 0)]), "#FFC9A8", 0.22, A, alpha=0.22),
    path(oval(0, 0, 3), "#FFF6D0", 0.22, A, (0, -346), moves=[move("scale", 3, 0.6, 1.8, 0.6), move("alpha", 3, 0.3, 1, 0.3)]),
    *row(3, 420, 10, 42, (54, 86), 0.70, 0.3, ("#D99AA8", "#A88AB0", "#8F6A90", "#B87A8A"), False),
    *[path(d, c, 0.35, (0.2, 0.36), moves=[move("y", 12, -10, 12, -10), move("x", 24, -14, 22, -14)]) for d, c in ((oval(0, 0, 27, 30) + poly([(-20, 20), (20, 20), (7, 42), (-7, 42)]), "#F27A6B"), (curve([(-9, -29), (-14, 0), (-6, 40), (6, 40), (14, 0), (9, -29)], True), "#FFE3B0"), (rect(-6, 50, 12, 9), "#8A4A40"), (rect(-6, 41, 1, 10) + rect(5, 41, 1, 10), "#8A4A40"))],
    *row(8, 460, 26, 62, (62, 104), 0.82, 0.5, ("#F2C9B0", "#7F86A8", "#7A5A78", "#C2705E"), True), *row(12, 500, 20, 54, (80, 120), 0.95, 0.7, ("#B88A9A", "#5A5F88", "#4A3A5E", "#A85A50"), True),
    *[path("".join(shifted(bird(s), x, y) for x, y in flock), "#5E4A6E", 0.8, (0.5, 0.3), moves=[move("x", 12, -520, 520, ease="line"), move("y", 12, 30, -30, 10, -20, 30), m]) for s, m in zip((1, 0.2, -0.6, 0.2), flick(4, 0.8, 0.1))],
    *[path(oval(0, 0, 9) + oval(8, -5, 7), "#FFF3EC", 0.45, (0.5, 0.82), (-108, -100), moves=[move("y", 6, 0, -90, phase=i / 4, ease="line"), move("x", 6, 0, 30, phase=i / 4), move("scale", 6, 0.4, 1.7, phase=i / 4), move("alpha", 6, (0, 0), (0.2, 0.5), (1, 0), phase=i / 4)]) for i in range(4)]]
write(__file__, layers, ["#9FB4E0", "#E8BFD6", "#FFD3B8", "#FFE3B8"], [0, 0.28, 0.5, 0.66], L, still=6)

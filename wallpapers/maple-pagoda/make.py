"""Writes live.json: a pagoda among red maples. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, q = 24, (0.5, 0.70), random.Random(8)
eave = lambda w, y, h: curve([(-w, y - 6), (-w * 0.6, y - 1), (0, y), (w * 0.6, y - 1), (w, y - 6)]) + f"L{n(w * 0.42)} {n(y - h)}L{n(-w * 0.42)} {n(y - h)}Z"
tiers, walls, bands, light = "", "", "", ""
for i in range(5):
    w, y = 96 - i * 11, -40 - i * 50
    tiers += eave(w, y, 20); walls += rect(-w * 0.5, y - 1, w, 40)
    bands += rect(-w * 0.55, y + 30, w * 1.1, 4) + "".join(rect(-w * 0.5 + k * w / 4 - 1.5, y, 3, 38) for k in range(5))
    light += "".join(rect(-w * 0.5 + (k + 0.5) * w / 4 - 5, y + 9, 10, 17) for k in range(4))
def crown(seed, w, h, m, lo, hi):
    r = random.Random(seed)
    return "".join(oval(math.cos(a) * w * d, math.sin(a) * h * d, r.uniform(lo, hi)) for a, d in ((r.random() * 6.28, r.random() ** 0.5) for _ in range(m)))
leaf = lambda s: poly([(0, -9 * s), (2.4 * s, -3.4 * s), (8 * s, -5 * s), (4.4 * s, 0), (6 * s, 5 * s), (0, 2.6 * s), (-6 * s, 5 * s), (-4.4 * s, 0), (-8 * s, -5 * s), (-2.4 * s, -3.4 * s)])
fly = lambda i: path(leaf(q.uniform(0.9, 1.5)), q.choice(["#E8483F", "#F2743F", "#F7A84B", "#C2303F"]), 0.92, (q.random(), 0), moves=[move("y", (e := q.choice([8, 12])), -40, 1000, phase=(p := q.random()), ease="line"), move("x", e / 2, -26, 26, -26, phase=p), move("turn", e / 2, 0, 360 * q.choice([-1, 1]), phase=p, ease="line")])
sway = lambda p: [move("x", 6, -2, 3, -2, phase=p)]
layers = [
    path(oval(0, 0, 76), "#FFF1D6", 0.02, (0.68, 0.24)), *glow("#FFE9C9", 190, 0.1, 5, 0.02, (0.68, 0.24), near=0.45),
    path(hills(560, [90, 170, 120, 210, 140, 180]), "#E0A8A8", 0.06, (0.2, 0.68), tile=560), path(hills(480, [60, 120, 80, 140, 90]), "#C98A98", 0.1, (0.6, 0.70), tile=480),
    *[path(oval(0, 0, 170, 13) + oval(150, 8, 120, 10), "#FFF1E6", d, (0, y), tile=520, alpha=0.5, moves=[move("x", 24, 0, s * 520, ease="line")]) for y, d, s in ((0.50, 0.11, 1), (0.60, 0.11, -1))],
    path(rect(-1.5, -322, 3, 70) + "".join(rect(-7 + i * 0.7, -312 + i * 7, 14 - i * 1.4, 2.4) for i in range(5)), "#6B3A3A", 0.3, A), path(walls, "#D9523F", 0.3, A), path(light, "#FFE3A0", 0.31, A, moves=[move("alpha", 6, 0.8, 1, 0.8)]), path(bands, "#8A2F3A", 0.31, A), path(tiers, "#4A3448", 0.32, A), path(rect(-62, -2, 124, 10) + rect(-74, 8, 148, 10), "#A88A8A", 0.3, A),
    path(ALL(), "#8A4A52", 0.35, (0.5, 0.715)), path(poly([(-16, 0), (16, 0), (74, 300), (-74, 300)]), "#D9B8A0", 0.36, (0.5, 0.72)), path("".join(rect(-18 - 6 * i, 8 + i * i * 6, 36 + 12 * i, 2 + i) for i in range(8)), "#B8948A", 0.36, (0.5, 0.72)),
    *[l for x, s, p in ((-100, 1, 0), (108, 1.1, 0.5)) for l in [path(rect(-7, -4, 14, 40) + rect(-14, 34, 28, 8) + rect(-13, -26, 26, 22) + poly([(-20, -26), (0, -40), (20, -26)]), "#7A7488", 0.45, (0.5, 0.78), (x, 0)), path(rect(-7, -21, 14, 13), "#FFD98A", 0.46, (0.5, 0.78), (x, 0), moves=[move("alpha", 2, 1, 0.6, 0.95, 0.7, 1, phase=p)])]],
    *[path(crown(sd, w, h, 42, 8, 17), c, 0.55, at, moves=sway(sd / 9)) for sd, w, h, c, at in ((1, 86, 62, "#A82F3F", (0, 0.66)), (2, 74, 52, "#D9483F", (0, 0.645)), (3, 54, 40, "#F2743F", (0, 0.63)), (4, 90, 60, "#A82F3F", (1, 0.68)), (5, 76, 50, "#D9483F", (1, 0.665)), (6, 56, 38, "#F7944B", (1, 0.65)))],
    path(curve([(-60, 20), (10, 26), (60, 60), (130, 66)]) + curve([(10, 26), (50, 14), (96, 22)]), None, 0.8, (0, 0), (0, -22), stroke="#4A2A34", width=6, moves=[move("turn", 8, -1, 1.4, -1)]), *[path(crown(sd, 100, 30, 34, 7, 13), c, 0.82, (0, 0), (44, y), moves=[move("turn", 8, -1, 1.4, -1)]) for sd, c, y in ((11, "#B8303F", 34), (12, "#E8553F", 28), (13, "#F7944B", 22))],
    *[fly(i) for i in range(13)], path("".join(shifted(leaf(1), q.uniform(0, 400), q.uniform(10, 260)) for _ in range(44)), "#D9483F", 0.6, (0, 0.72), tile=400, alpha=0.85)]
write(__file__, layers, ["#F2C9B8", "#F7DCC4", "#F2B8A8"], [0, 0.35, 0.7], L, still=4)

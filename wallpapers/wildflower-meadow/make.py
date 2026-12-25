"""Writes live.json: a pastel painting: a meadow in the wind. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, q = 16, random.Random(8)
wind = lambda p, a: [move("turn", 8, -a, a, -a * 0.4, a * 1.2, -a, phase=p)]
def stems(seed, m, lo, hi, w):
    s = random.Random(seed)
    return [(x, s.uniform(lo, hi), s.uniform(-14, 14)) for x in sorted(s.uniform(0, w) for _ in range(m))]
blade = lambda x, h, b, t: curve([(x, 20), (x + b * 0.3, -h * 0.5), (x + b, -h), (x + b * 0.3 + t, -h * 0.5), (x + t * 1.4, 20)], True)
def heads(l, kind, s):
    """The flowers of a clump as (path, color)."""
    out = {}
    def add(c, d):
        out[c] = out.get(c, "") + d
    for x, h, b in l:
        X, Y = x + b, -h
        if kind == "daisy":
            add("#FFFDF6", "".join(oval(X + 7 * s * math.cos(k * 0.785), Y + 6.4 * s * math.sin(k * 0.785), 3.7 * s) for k in range(8))); add("#F9CF6E", oval(X, Y, 4.4 * s))
        elif kind == "poppy":
            add("#F0907F", oval(X - 5 * s, Y, 8 * s, 7.4 * s) + oval(X + 5 * s, Y, 8 * s, 7.4 * s)); add("#F7B3A0", oval(X, Y + 2 * s, 8 * s, 6 * s)); add("#7A5A6E", oval(X, Y - 1, 2.8 * s))
        elif kind == "bell":
            add("#A9A0E0", "".join(oval(X + (k % 2 * 2 - 1) * 3.4 * s, Y + k * 5.4 * s, 3.8 * s, 3.4 * s) for k in range(7))); add("#D0C8F5", "".join(oval(X + (k % 2 * 2 - 1) * 3.4 * s - 1, Y + k * 5.4 * s - 1, 1.7 * s) for k in range(7)))
        else:
            add("#F4B4CE", "".join(oval(X + 6 * s * math.cos(k * 1.2566), Y + 6 * s * math.sin(k * 1.2566), 5 * s) for k in range(5))); add("#FFF3C4", oval(X, Y, 3 * s))
    return [(d, c) for c, d in out.items()]
def clump(at, off, kind, l, s, d, p, green, a=2.0):
    m = wind(p, a)
    return [path("".join(blade(x, h, b, 2.2 * s) for x, h, b in l), green, d, at, off, moves=m), *[path(h, c, d, at, off, moves=m) for h, c in heads(l, kind, s)]]
span = lambda seed, m, lo, hi, w: [(x - w / 2, h, b) for x, h, b in stems(seed, m, lo, hi, w)]
grass = lambda seed, m, lo, hi, w: "".join(blade(x, h, b, 3) for x, h, b in stems(seed, m, lo, hi, w))
layers = [
    *[path("".join(oval(q.uniform(0, 460), q.uniform(0, 330), q.uniform(40, 110), q.uniform(9, 22)) for _ in range(9)), c, 0.03, (0, 0), tile=460, alpha=0.4, moves=[move("x", 16, 0, s * 460, ease="line")]) for c, s in (("#FFFFFF", 1), ("#FFE3EC", 1), ("#E3F0FF", -1))], path(oval(0, 0, 40), "#FFF6D8", 0.04, (0.30, 0.20)), *glow("#FFF1CC", 140, 0.12, 5, 0.04, (0.30, 0.20), near=0.4),
    path(hills(560, [60, 110, 70, 130, 90]), "#C4D6E8", 0.08, (0.1, 0.60), tile=560), path(hills(500, [30, 70, 40, 86]), "#BFDCC8", 0.12, (0.4, 0.64), tile=500), path(hills(460, [10, 32, 16, 40]), "#A9D0AC", 0.2, (0.2, 0.70), tile=460),
    *[path("".join(oval(q.uniform(0, 420), 150 * (v := q.random()) - 10, 1.6 + 3 * v) for _ in range(60)), c, 0.25, (0, 0.70), tile=420, alpha=0.9, moves=[move("x", 8, -1.5, 1.5, -1.5, phase=p)]) for c, p in (("#FFFDF6", 0), ("#F4B4CE", 0.3), ("#F7C98A", 0.5), ("#B7AEEA", 0.8))],
    path(grass(5, 70, 30, 76, 420), "#8FC29A", 0.4, (0, 0.88), tile=420, moves=[move("x", 8, -2, 2, -2)]), path(hills(420, [0, 26, 8, 34, 12]), "#8FC29A", 0.39, (0, 0.88), tile=420),
    *clump((0.22, 0.92), (0, 0), "bell", span(1, 7, 110, 190, 130), 1.25, 0.5, 0.1, "#7DB389"), *clump((0.80, 0.92), (0, 0), "poppy", span(2, 6, 120, 210, 130), 1.4, 0.55, 0.4, "#74AC86"), *clump((0.5, 0.95), (0, 0), "daisy", span(3, 8, 90, 170, 200), 1.3, 0.6, 0.7, "#6BA382"), *clump((0.06, 0.98), (0, 0), "pink", span(4, 5, 110, 170, 90), 1.4, 0.7, 0.25, "#639C7C"), *clump((0.95, 0.99), (0, 0), "daisy", span(6, 5, 90, 150, 90), 1.5, 0.7, 0.9, "#639C7C"),
    path(grass(7, 60, 30, 90, 420), "#5A9276", 0.8, (0, 1.0), tile=420, moves=[move("x", 8, -3, 3, -3, phase=0.3)]),
    *[path(d, c, 0.75, (0.5, 0.66), moves=b) for b in [along(16, lambda t: (120 * math.sin(6.28319 * t), 50 * math.sin(12.5664 * t) + 8 * math.sin(6.28319 * 6 * t)), 48, turn=False)] for d, c in ((oval(-4, -7, 6, 4) + oval(4, -8, 6, 4), "#FFFFFF"), (oval(0, 0, 9, 6.4), "#F9CF6E"), (rect(-4, -6, 2.6, 12) + rect(1.4, -6, 2.6, 12) + oval(8, -1, 1.6), "#6B5360"))],
    *falling(16, (-20, -8), [[(oval(0, 0, 1.8), "#FFFFFF")], [(oval(0, 0, 1.3), "#FFF3C4")]], L, 4, 10, (8, 20), (4, 8), 0.9, 0.9)]
write(__file__, layers, ["#BFDDF5", "#E2ECF7", "#FFF0E2"], [0, 0.35, 0.65], L, still=2)

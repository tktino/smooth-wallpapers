"""Writes live.json: raked sand around still stones. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.5)
STONES = [(-70, -150, 58, 40), (84, 20, 74, 52), (-60, 190, 48, 34)]
def lines(shift):
    """Raked lines, pushed aside by the stones."""
    d = ""
    for k in range(-40, 41):
        y0 = k * 12 + shift
        pts = []
        for i in range(-13, 14):
            x, y = i * 34, y0
            for sx, sy, a, b in STONES:
                dx, dy = (x - sx) / (a * 1.5), (y0 - sy) / (b * 1.5)
                y += (1 if y0 >= sy else -1) * b * 0.95 * math.exp(-(dx * dx + dy * dy) * 1.1)
            pts.append((x, y))
        d += curve(pts)
    return d
stone = lambda s, x, y, a, b: [path(oval(6, 10, a * 1.04, b * 0.98), "#A8977C", 0.3, A, (x, y), alpha=0.5), path(curve([(a * r * math.cos(t), b * r * math.sin(t)) for t, r in ((i * 0.785, random.Random(s * 9 + i).uniform(0.88, 1.04)) for i in range(8))], True), "#6E7378", 0.4, A, (x, y)), path(curve([(a * 0.74 * r * math.cos(t) - a * 0.1, b * 0.66 * r * math.sin(t) - b * 0.18) for t, r in ((i * 0.785, random.Random(s * 9 + i).uniform(0.88, 1.04)) for i in range(8))], True), "#8A9096", 0.41, A, (x, y)), path(oval(-a * 0.3, -b * 0.4, a * 0.26, b * 0.14), "#A9AFB4", 0.42, A, (x, y)), path("".join(oval(a * math.cos(t) * 0.9, b * math.sin(t) * 0.86 + 3, 7, 4.6) for t in (0.6, 0.9, 1.25, 1.6, 2.1)), "#7F9A62", 0.43, A, (x, y))]
leaf = [curve([(0, -9), (6, -2), (0, 10), (-6, -2)], True)]
fall_ = [move("x", 24, (0, 60), (0.35, -10), (0.7, -10), (1, -230)), move("y", 24, (0, -460), (0.12, -260), (0.35, 96), (0.7, 96), (1, 470)), move("turn", 24, (0, 0), (0.12, 130), (0.35, 40), (0.7, 40), (1, 260))]
branch = curve([(20, -10), (-60, 26), (-130, 30), (-190, 60)])
layers = [path(lines(0), None, 0.1, A, stroke="#CDBD9C", width=2.2), path(lines(2.4), None, 0.11, A, stroke="#F4EAD4", width=1.6), *[l for i, s in enumerate(STONES) for l in stone(i + 1, *s)],
          path(branch, None, 0.2, (1, 0.03), (-8, 22), stroke="#8A7A60", width=6, alpha=0.22, moves=[move("turn", 12, -1, 1.2, -1)]),
          path("".join(oval(x, y, 15, 11) for x, y in ((-40, 14), (-70, 34), (-96, 16), (-124, 38), (-150, 30), (-176, 60), (-196, 50), (-20, 6))), "#8A7A60", 0.2, (1, 0.03), (-8, 22), alpha=0.18, moves=[move("turn", 12, -1, 1.2, -1)]),
          path(oval(4, 8, 7, 8), "#A8977C", 0.6, A, alpha=0.5, moves=fall_[:2] + [move("alpha", 24, (0, 0), (0.3, 0), (0.35, 1), (0.7, 1), (0.75, 0), (1, 0))]), path(leaf[0], "#D9643F", 0.7, A, moves=fall_), path(poly([(0, -9), (0, 12)], False), None, 0.71, A, stroke="#A8402F", width=1, moves=fall_)]
write(__file__, layers, ["#EADFC6", "#E3D6B8"], [0, 1], L, still=12, calm=("#EADFC6", 0.30))

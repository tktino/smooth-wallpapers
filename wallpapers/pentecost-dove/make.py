"""Writes live.json: Pentecost: a white dove and tongues of fire in colored glass. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.46)
q = random.Random(8)
P = lambda r, a: (r * math.cos(a), r * math.sin(a))
INKS = ["#C8323F", "#E85F3F", "#F2963F", "#F7C04B", "#A8283F", "#D9483F"]
glass = {}
for r0, r1, k in ((58, 96, 12), (96, 140, 18), (140, 190, 24), (190, 246, 30), (246, 310, 36), (310, 386, 40), (386, 480, 44)):
    for i in range(k):
        a, b = 6.28319 * i / k, 6.28319 * (i + 1) / k
        glass.setdefault((INKS[(i * 5 + k) % 6], q.randrange(2)), []).append(poly([P(r0, a), P(r1, a), P(r1, b), P(r0, b)]))
lead = "".join(poly(around(0, 0, r, r, 6)) for r in (58, 96, 140, 190, 246, 310, 386)) + "".join(poly([P(r0, 6.28319 * i / k), P(r1, 6.28319 * i / k)], False) for r0, r1, k in ((58, 96, 12), (96, 140, 18), (140, 190, 24), (190, 246, 30), (246, 310, 36), (310, 386, 40), (386, 480, 44)) for i in range(k))
wing = lambda s: curve([(s * 6, 0), (s * 30, -34), (s * 74, -58), (s * 118, -62), (s * 104, -38), (s * 92, -34), (s * 84, -18), (s * 70, -16), (s * 58, 0), (s * 44, 0), (s * 26, 16)], True)
fly = [move("y", 6, 0, -8, 0), move("scale", 6, 1, 1.03, 1)]
layers = [path("".join(d), c, 0.05, A, moves=[move("alpha", (8, 12)[w], 1, 0.7, 1, phase=INKS.index(c) / 6)]) for (c, w), d in glass.items()] + [path(lead, None, 0.1, A, stroke="#3A1420", width=3.4), *glow("#FFF0B0", 150, 0.16, 6, 0.2, A, moves=[move("alpha", 6, 0.8, 1, 0.8)], near=0.25), path(oval(0, 0, 56), "#FFE48F", 0.2, A), path(ring(24, 30, 112, 0.5), "#FFF6D0", 0.21, A, alpha=0.6, moves=[move("turn", 24, 0, 15, 0)]),
          *art(A, (0, 0), 0.5, [(curve([(-10, 40), (-22, 74), (0, 82), (22, 74), (10, 40)], True), "#F2EEE4"), (wing(1) + wing(-1), "#FFFFFF"), (curve([(-15, 18), (-13, -14), (0, -36), (13, -14), (15, 18), (0, 48)], True), "#FFFFFF"), ("".join(poly([(s * 40, -14 + 9 * k), (s * (92 - 12 * k), -34 + 13 * k), (s * 40, -11 + 9 * k)]) for s in (-1, 1) for k in range(3)), "#D9D4CC"), (poly([(-3.6, -32), (3.6, -32), (0, -42)]), "#F2A83F")], fly),
          *[f for i in range(7) for f in flame(A, -132 + 44 * i, 172 + 16 * math.cos((i - 3) * 0.9), 1.5, i / 7, 0.6, 30, c="#FF7A2F")]]
write(__file__, layers, ["#7A1F33", "#B8382F"], [0, 1], L, still=2, calm=("#7A1F33", 0.32, 0.10))

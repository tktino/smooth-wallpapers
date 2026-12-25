"""Writes live.json: tiles that turn a quarter, one after another. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

C, ROWS = 90, 10
INK, RED, SUN, BLUE, PINK, SAND = "#22303C", "#E4572E", "#F2B134", "#2E6F95", "#F3B8A8", "#F4EBDA"
r = random.Random(16)
half = C / 2
arc = lambda q, a0, a1, cx, cy: [(cx + q * math.cos(math.radians(a)), cy + q * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 6)]
SHAPES = [  # all lie inside their tile, with the middle of the tile at 0, 0
    lambda: poly([(-half, -half)] + arc(C, 0, 90, -half, -half)),                       # a quarter
    lambda: poly(arc(half, 180, 360, 0, 0)) + poly(arc(half, 180, 360, 0, half)),       # two halves
    lambda: poly([(-half, -half), (half, -half), (-half, half)]),                       # a corner
    lambda: poly(arc(half, 0, 90, -half, -half) + [(-half, -half)]) + poly(arc(half, 180, 270, half, half) + [(half, half)]),  # two small quarters
]
back = {c: "" for c in (RED, SUN, BLUE, PINK, INK)}
turns, last = [], None
for j in range(ROWS):
    for i in range(4):
        ground = r.choice([RED, SUN, BLUE, PINK, INK, SAND, SAND])
        ink = r.choice([c for c in (RED, SUN, BLUE, PINK, INK, SAND) if c != ground and {c, ground} not in ({RED, PINK}, {INK, BLUE})])
        x, y = i * C, (j - ROWS / 2) * C
        if ground != SAND:
            back[ground] += rect(x, y, C + 0.4, C + 0.4)
        k = r.randrange(4) * 90
        spin = [(0, k)]
        for q in range(1, 5):
            t = q / 4 - 0.03
            spin += [(t - 0.045, k + 90 * (q - 1)), (t, k + 90 * q)]
        spin += [(1, k + 360)]
        turns.append(path(r.choice(SHAPES)(), ink, 0.25 + 0.5 * ((i + j) % 2), (0.5, 0.5), (x + half - 2 * C, y + half), tile=4 * C, moves=[move("turn", 48, *spin, phase=(i * 0.083 + j * 0.061) % 1)]))
layers = [path(d, c, 0.1, (0.5, 0.5), (-2 * C, 0), tile=4 * C) for c, d in back.items() if d] + turns
write(__file__, layers, [SAND, SAND], [0, 1], 48, still=5, calm=(SAND, 0.32))

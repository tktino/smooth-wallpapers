"""Writes live.json: a circuit board where every signal finds its way. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, G, q = 12, 24, random.Random(17)
W, H = 16, 34                                                     # cells of 24 units: 384 wide, repeats sideways
used, runs = set(), []
def grow():
    """A line that turns by 45 degrees and never touches another."""
    for _ in range(4000):
        x, y = q.randrange(W), q.randrange(H)
        if (x, y) in used:
            continue
        way, line = q.randrange(8), [(x, y)]
        for _ in range(q.randint(4, 12)):
            if q.random() < 0.35:
                way = (way + q.choice((-1, 1))) % 8
            dx, dy = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)][way]
            nx, ny = x + dx, y + dy
            if not (0 <= nx < W and 0 <= ny < H) or (nx, ny) in used or (nx, ny) in line or dx and dy and ((x, ny) in used and (nx, y) in used):
                break
            x, y = nx, ny; line.append((x, y))
        if len(line) > 3:
            return line
CHIPS = [(5, 9, 6, 6), (1, 22, 4, 5), (10, 25, 5, 4), (11, 2, 4, 3)]
for cx, cy, w, h in CHIPS:
    used.update((x, y) for x in range(cx - 0, cx + w) for y in range(cy, cy + h))
for _ in range(62):
    l = grow()
    if l:
        used.update(l); runs.append(l)
spot = lambda c: (c[0] * G + 12, c[1] * G + 12)
AT = (0, 0)
trace = "".join(poly([spot(c) for c in l], False) for l in runs)
ends = "".join(oval(*spot(c), 4.6) for l in runs for c in (l[0], l[-1]))
hole = "".join(oval(*spot(c), 2) for l in runs for c in (l[0], l[-1]))
def signal(l, c, every, p):
    far = [0]
    for a, b in zip(l, l[1:]):
        far.append(far[-1] + math.dist(a, b))
    k = [(0, l[0])] + [(0.1 + 0.6 * f / far[-1], c_) for f, c_ in zip(far, l)] + [(1, l[-1])]
    m = [move(w, every, *[(t, spot(v)[i]) for t, v in k], phase=p, ease="line") for i, w in enumerate("xy")] + [move("alpha", every, (0, 0), (0.08, 0), (0.11, 1), (0.68, 1), (0.74, 0), (1, 0), phase=p)]
    return [path(oval(0, 0, 9), c, 0.4, AT, alpha=0.25, tile=384, moves=m), path(oval(0, 0, 3.6), "#FFFFFF", 0.41, AT, tile=384, moves=m)]
longest = sorted(runs, key=len)[::-1]
layers = [path(trace, None, 0.1, AT, (0, 1.5), tile=384, stroke="#0A2A2C", width=5), path(trace, None, 0.11, AT, tile=384, stroke="#2FA88F", width=2.6), path(ends, "#D9B25F", 0.2, AT, tile=384), path(hole, "#0E3436", 0.2, AT, tile=384), path(trace, None, 0.12, AT, tile=384, stroke="#8FF0D0", width=1, moves=[move("alpha", 6, 0.1, 0.6, 0.1)])]
layers += [s for i, l in enumerate(longest[:16]) for s in signal(l, ("#5FF0C8", "#FFD26B", "#FF8FB0", "#8FC8FF")[i % 4], (4, 6, 3)[i % 3], i * 0.31 % 1)]
pins = "".join(rect(cx * G + 6 + i * 12, cy * G - 1, 5, 8) + rect(cx * G + 6 + i * 12, (cy + h) * G - 7, 5, 8) for cx, cy, w, h in CHIPS for i in range(w * 2 - 1)) + "".join(rect(cx * G - 1, cy * G + 6 + i * 12, 8, 5) + rect((cx + w) * G - 7, cy * G + 6 + i * 12, 8, 5) for cx, cy, w, h in CHIPS for i in range(h * 2 - 1))
layers += [path(pins, "#D9DEE0", 0.5, AT, tile=384), path("".join(poly(rounded(cx * G + 6, cy * G + 6, w * G - 12, h * G - 12, 5)) for cx, cy, w, h in CHIPS), "#152226", 0.5, AT, tile=384), path("".join(poly(rounded(cx * G + 14, cy * G + 14, w * G - 28, h * G - 28, 3)) for cx, cy, w, h in CHIPS), "#22363B", 0.5, AT, tile=384), path("".join(oval(cx * G + 22, cy * G + 22, 3) for cx, cy, w, h in CHIPS), "#5A7278", 0.5, AT, tile=384)]
# the big chip smiles, and winks once a loop
X, Y = 5 * G + 72, 9 * G + 72
layers += [path(rect(X - 24, Y - 14, 9, 16), "#5FF0C8", 0.55, AT, tile=384), path(rect(X + 15, Y - 14, 9, 16), "#5FF0C8", 0.55, AT, tile=384, moves=[move("alpha", 12, (0, 1), (0.7, 0), (0.74, 1), (1, 1), ease="step")]), path(rect(X + 13, Y - 7, 13, 4), "#5FF0C8", 0.55, AT, tile=384, moves=[move("alpha", 12, (0, 0), (0.7, 1), (0.74, 0), (1, 0), ease="step")]), path(rect(X - 18, Y + 14, 6, 6) + rect(X - 12, Y + 20, 24, 6) + rect(X + 12, Y + 14, 6, 6), "#5FF0C8", 0.55, AT, tile=384)]
layers += [path(oval(x * G + 12, y * G + 12, 5), c, 0.56, AT, tile=384, moves=[move("alpha", e, 0.15, 1, 0.15, phase=p)]) for x, y, c, e, p in ((2.5, 24, "#FF6F6F", 2, 0), (12, 26.5, "#FFD26B", 3, 0.3), (12.5, 3, "#8FC8FF", 4, 0.6))]
write(__file__, layers, ["#0F3F42", "#0D3338", "#0A282E"], [0, 0.5, 1], L, still=2, calm=("#0F3F42", 0.30))

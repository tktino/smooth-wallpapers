"""Writes live.json: Hajj and Eid al-Adha: pilgrims in white walk around the Kaaba. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 48, (0.5, 0.52)
q = random.Random(11)
P = lambda r, a: (r * math.cos(a), r * math.sin(a))
people = {}
for i, r in enumerate(range(78, 332, 15)):
    band = min(1, i // 6)
    for k in range(int(r * 6.28 / (12.8 + i * 1.8))):
        a = (k + q.uniform(0.1, 0.9)) * (12.8 + i * 1.8) / r
        x, y = P(r + q.uniform(-4, 4), a)
        people.setdefault((band, q.choice(("#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#3F4456" if q.random() < 0.6 else "#8FA8A0"))), []).append((x, y))
# seen from above they go to the left around it, as pilgrims do
layers = [path("".join(rect(x, 0, 1, 1200) for x in range(0, 360, 24)) + "".join(rect(0, y, 360, 1) for y in range(0, 1200, 24)), "#D3C8B4", 0.02, (0, 0), tile=360), *[path(poly(around(0, 0, r, r, 6)), None, 0.03, A, stroke="#C9BDA4", width=w) for r, w in ((338, 6), (352, 2), (62, 2))]]
for band in (0, 1):
    layers += [path("".join(dot(x + 1.6, y + 2, 3.8) for (b, c), l in sorted(people.items()) if b == band for x, y in l), "#8F8266", 0.1, A, alpha=0.45, moves=[move("turn", (24, 48)[band], 0, -360, ease="line")])]
for (band, c), l in sorted(people.items()):
    layers += [path("".join(dot(x, y, 3.8) for x, y in l), c, 0.12, A, moves=[move("turn", (24, 48)[band], 0, -360, ease="line")])]
# The way around goes from the Black Stone along the wall with the door, then past the low half circle (Hatim)
side = lambda a, b, lo, hi: poly([(a[0] - 10 * lo, a[1] - 16 * lo), (b[0] - 10 * lo, b[1] - 16 * lo), (b[0] - 10 * hi, b[1] - 16 * hi), (a[0] - 10 * hi, a[1] - 16 * hi)])
SW, SE, NE, NW = (-34, 34), (34, 34), (34, -34), (-34, -34)
layers += art(A, (0, 0), 0.4, [(poly([SW, SE, NE, (46, -24), (46, 46), (-24, 46)]), "#9A8C70"), (poly(around(0, -37, 27, 27, 10, 180, 360) + around(0, -37, 21, 21, 10, 180, 360)[::-1]), "#FFFFFF"), (poly([SW, SE, NE, NW]) + side(SW, SE, 0, 1) + side(SE, NE, 0, 1), "#17171D"), (side(SE, NE, 0, 1), "#24242D"), (side(SW, SE, 0.62, 0.76) + side(SE, NE, 0.62, 0.76) + side((34, 24), (34, 10), 0.14, 0.52), "#E0B04A"), (poly([(x - 10, y - 16) for x, y in (SW, SE, NE, NW)]), "#17171D"), (poly([(x * 0.9 - 10, y * 0.9 - 16) for x, y in (SW, SE, NE, NW)]), "#E9E6DF"), (rect(-12, -60, 5, 12), "#E0B04A"), (oval(34, 32, 3.6, 4.6), "#F2F5FA"), (oval(62, 4, 5), "#E0B04A"), (oval(62, 4, 2.6), "#FFF3C4")])
dove = [curve([(0, -7), (-4, 0), (-16, -5), (-8, 3), (-3, 5), (0, 12), (3, 5), (8, 3), (16, -5), (4, 0)], True), curve([(0, -7), (-3, 0), (-8, 5), (-5, 7), (-2, 5), (0, 12), (2, 5), (5, 7), (8, 5), (3, 0)], True)]
layers += [path(d, "#FFFFFF", 0.8, (0.5, 0.5), off, moves=[*along(24, lambda t: (220 * math.sin(6.28319 * t), 300 * math.cos(6.28319 * t)), 48, p), f]) for off, p in (((0, 0), 0), ((24, 20), 0.02)) for d, f in zip(dove, flick(2, 0.5, p + 0.03))]
write(__file__, layers, ["#EDE4D3", "#E6DBC6"], [0, 1], L, still=2)

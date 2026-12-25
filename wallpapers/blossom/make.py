"""Writes live.json: a cherry branch, a pale mountain and petals on the wind. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

r = random.Random(12)
def flower(x, y, s, a):
    return "".join(oval(x + s * 0.62 * math.cos(a + i * 1.2566), y + s * 0.62 * math.sin(a + i * 1.2566), s * 0.5) for i in range(5))

BOUGH = [(30, -40), (-20, -8), (-70, 6), (-118, 34), (-172, 40), (-228, 66)]
TWIGS = [[(-70, 6), (-96, -10), (-132, -16)], [(-118, 34), (-140, 62), (-150, 96)], [(-20, -8), (-34, 30), (-30, 74), (-44, 108)], [(-172, 40), (-196, 28), (-214, 30)]]
def ribbon(pts, wide, end):
    """A line that grows thinner."""
    up, down = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        w = (wide + (end - wide) * i / (len(pts) - 1)) / 2
        up.append((x - (b[1] - a[1]) / l * w, y + (b[0] - a[0]) / l * w))
        down.append((x + (b[1] - a[1]) / l * w, y - (b[0] - a[0]) / l * w))
    return curve(up + down[::-1], True)
spots = []
for l, k in [(BOUGH, 26)] + [(t, 9) for t in TWIGS]:
    for _ in range(k):
        i = r.randrange(len(l) - 1)
        f = r.random()
        spots.append((l[i][0] + (l[i + 1][0] - l[i][0]) * f + r.gauss(0, 9), l[i][1] + (l[i + 1][1] - l[i][1]) * f + r.gauss(0, 9)))
sway = [move("turn", 13, -1.4, 1.6, -1.4)]
HANG = (1, 0.12)
def blooms(which, size, depth):
    f = [(x, y, size * r.uniform(0.8, 1.2), r.random() * 6) for x, y in which]
    return f
back, mid, top = blooms(spots[::3], 15, 0), blooms(spots[1::3], 14, 0), blooms(spots[2::3], 13, 0)
petals = [{"rows": rows, "colors": {"x": a, "y": b}} for rows, a, b in ((["xx.", "xxy", ".yy"], "#F7B4C6", "#EE94AF"), ([".xx", "xxy"], "#FBD3DD", "#F2A9BD"), (["x.", "xx", ".y"], "#F19DB5", "#E27F9D"))]
layers = [
    path(oval(0, 0, 92), "#FFF8EC", 0.02, (0.36, 0.36), alpha=0.9), path(oval(0, 0, 112), "#FFF8EC", 0.02, (0.36, 0.36), alpha=0.35),
    path("M-420 0C-250 -20 -150 -110 -40 -206L-26 -200L-8 -210L12 -204L34 -211C130 -110 240 -20 420 0V900H-420Z", "#B79BC0", 0.12, (0.56, 0.74)),
    path("M-92 -160C-72 -180 -56 -192 -40 -206L-26 -200L-8 -210L12 -204L34 -211C52 -192 68 -176 86 -158L66 -166L54 -148L36 -162L20 -140L2 -160L-14 -138L-32 -160L-50 -144L-66 -160Z", "#FFF4F2", 0.12, (0.56, 0.74)),
    path(hills(520, [16, 44, 30, 62, 34, 50, 20]), "#E7C3D2", 0.2, (0.2, 0.75), tile=520, alpha=0.75),
    path(hills(460, [20, 54, 38, 70, 30, 46]), "#C58BA6", 0.35, (0.5, 0.86), tile=460), path(hills(380, [14, 40, 26, 48, 22]), "#8E5A80", 0.45, (0.4, 0.95), tile=380),
    {"kind": "fall", "depth": 0.4, "seed": 4, "count": 26, "cell": 1.6, "speed": [16, 26], "drift": -12, "sway": [10, 26], "swing": [5, 9], "sprites": petals},
    path(flower_all := "".join(flower(*f) for f in back), "#EFA0B8", 0.7, HANG, moves=sway),
    path(ribbon(BOUGH, 15, 3), "#5B3350", 0.72, HANG, moves=sway), *[path(ribbon(t, 5.5, 1.6), "#5B3350", 0.72, HANG, moves=sway) for t in TWIGS],
    path("".join(flower(*f) for f in mid), "#F9C6D3", 0.74, HANG, moves=sway), path("".join(flower(*f) for f in top), "#FFE9EC", 0.76, HANG, moves=sway),
    path("".join(oval(x, y, s * 0.2) for x, y, s, _ in mid + top), "#D9587F", 0.77, HANG, moves=sway),
    {"kind": "fall", "depth": 0.9, "seed": 19, "count": 14, "cell": 3, "speed": [26, 42], "drift": -20, "sway": [14, 34], "swing": [4, 8], "sprites": petals}]
write(__file__, layers, ["#F8D8E0", "#FCE8E4", "#FBDCD6", "#E9B6C8"], [0, 0.35, 0.66, 1], 30, still=9)

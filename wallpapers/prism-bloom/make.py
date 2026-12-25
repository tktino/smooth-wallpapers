"""Writes live.json: the stone opens into a flower of seven glass petals over dark leaves, and closes again. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 12
CELL, AT, K = 2.4, (0.5, 0.61), 50.0
P = Plate(100, 50, 50, K)
u, v = P.u, P.v
N = 25


def petal(i, o):
    """One of the seven: a stone that stands on its corner, turned away from the middle as the flower opens."""
    a = (i - 3) * 360 / 7 * o
    x, y = spin(u, v, a)                                         # turned back
    y = y - 0.52 * o
    s = 1 - 0.28 * o
    # its slim side points to the middle once it is open
    return tri(x / s * (1 + 0.55 * o), y / s) * s / (1 + 0.40 * o), x / s, y / s


pics = []
for k in range(N):
    q = k / (N - 1)
    o = float(step(0, 1, np.array(q)))
    whole = glass(u, v)
    out, cover = np.zeros((*u.shape, 3)), np.full(u.shape, 9.0)
    for i in (3, 2, 4, 1, 5, 0, 6):
        d, x, y = petal(i, o)
        tone_ = COLORS[i] * 0.62 + 0.05
        vein = 0.82 + 0.30 * np.exp(-(x / 0.030) ** 2) * step(0.6, -0.4, y) + 0.18 * np.sin(np.abs(x) * 26 - y * 11)
        c = tone_ * (vein * (0.62 + 0.62 * np.clip((y + 0.55) / 1.1, 0, 1)))[..., None]
        c = glassy(d, c, P.px, 0.0, 0.17)
        on = d < 0
        # glass on glass: what lies behind shines through
        out = np.where(on[..., None], np.where((cover < 0)[..., None], c * 0.72 + out * 0.50, c), out)
        cover = np.minimum(cover, d)
    heart = np.exp(-(np.hypot(u, v) / (0.05 + 0.13 * o)) ** 2) * o
    r, a = np.hypot(u, v), np.arctan2(v, u)
    thread = (np.abs(np.hypot(r - 0.24 * o, (np.modf(np.abs(a / 6.28319 * 14 + 28))[0] - 0.5) * 6.28319 / 14 * np.maximum(r, 0.05))) < 0.026) & (o > 0.3)
    out = np.where((cover >= 0)[..., None], V(0.55, 0.16, 0.30), out)
    out = mix(out, V(2.4, 2.0, 1.1), np.clip(heart * 1.1, 0, 1))
    out = np.where(thread[..., None], V(2.2, 1.7, 0.7), out)
    blend = float(step(0.0, 0.16, np.array(q)))
    full = np.where((tri(u, v) < 0)[..., None], whole, 0) * (1 - blend) + out * blend
    pics.append(P.look(full, np.minimum(cover, r - 0.21 * o) if k else tri(u, v)))
sheet = Sheet(pics, 84, keep=("#FFFFFF",))
OPEN, SHUT, STEP = 0.10, 0.62, 1 / 120
show = [(0, 0)] + [(OPEN + i * STEP, i) for i in range(1, N)] + [(SHUT + i * STEP, N - 1 - i) for i in range(1, N)]
flower = film(sheet, pics, CELL, L, 0.55, AT, (0, 0), P.hold, show, dither=0.03)
WIDE = OPEN + N * STEP
# ---- big leaves in the dark, wet with dew, and the colors that fall on them
G = Plate(338, 96, 92, K, 2)
x, y = G.u, G.v
c = np.zeros((*x.shape, 3))
seen = np.zeros(x.shape, bool)
lamp, power = spill(x, y, 0.8)
LEAVES = [(-0.7, -0.5, 118, 2.0), (0.8, -0.4, 62, 2.0), (-3.0, -0.6, 25, 2.3), (3.0, -0.2, 155, 2.3), (-1.9, 0.9, -28, 1.5), (2.0, 1.0, 208, 1.5), (-2.5, -1.7, 48, 2.2), (2.6, -1.7, 132, 2.2), (-0.8, -2.2, 80, 1.7), (0.95, -2.2, 100, 1.7), (-1.5, -0.4, 200, 1.3), (1.6, -0.5, -20, 1.3), (0.1, -1.9, 90, 1.25)]
for j, (a, b, turn, long) in enumerate(LEAVES):
    p, q = spin(x - a, y - b, turn)
    t = np.clip(p / long, 0, 1)
    q = q - 0.10 * np.sin(t * 3)
    wide = 0.36 * long * np.sin(np.pi * np.clip(t, 0, 1) ** 0.72) ** 0.85
    d = np.maximum(np.abs(q) - wide, np.maximum(-p, p - long))
    on = d < 0
    rib = np.exp(-(q / 0.022) ** 2) + 0.55 * np.exp(-((np.modf(np.abs(p * 3.1 - np.abs(q) * 2.3 + 20))[0] - 0.5) / 0.07) ** 2)
    fold = 0.55 + 0.45 * np.tanh(q * 9) * (1 if j % 2 else -1)
    e = mix(rgb("#0E3A38"), rgb("#1E6A54"), fold) * (0.45 + 0.5 * rib + 0.5 * rough(x * 5, y * 5, j * 3.0))[..., None]
    e = e * (0.35 + 0.65 * np.clip(-d / 0.12, 0, 1))[..., None] + lamp * (power * (0.18 + 0.35 * rib))[..., None]
    e = e + V(0.5, 0.7, 0.8) * (np.exp(-((d + 0.02) / 0.016) ** 2) * 0.025)[..., None]
    c = np.where(on[..., None], e, c * np.where(np.abs(d) < 0.12, 0.6, 1)[..., None])
    seen |= on
c = c * (np.clip((96 / K - y) / 0.9, 0, 1) * step(-92 / K, -92 / K + 0.85, y))[..., None]
leaves = dust(G, c, 0.10, 0.04)
g = Sheet([leaves], 34)
bed = g.cut(g.rows(*leaves, 0.03), CELL, 0.2, AT, (0, 0), G.hold)
# ---- when it is open: light all around, pollen that rises, and one ring
shine = [flash(AT, (0, 0), CELL, r, col, 0.3, [move("alpha", L, (0, 0), (OPEN + 0.08, 0), (WIDE, a), (SHUT, a), (SHUT + 0.12, 0), (1, 0)), move("scale", 4, 1, 1.06, 1)]) for r, col, a in ((175, "#6A4AE0", 0.30), (130, "#E060B0", 0.30))]
pollen = []
for i in range(16):
    a = i * 2.39996
    r = 60 + 95 * float(chance(i, 2.0))
    ex, ey = math.cos(a) * r, math.sin(a) * r * 0.7 - 62
    t = WIDE - 0.02 + 0.012 * i
    pollen.append(pixels(["x"] if i % 3 else [".x.", "xxx", ".x."], {"x": ("#FFE890", "#FFFFFF", "#FFB0E0", "#A0F0FF")[i % 4]}, CELL * 0.8, 0.8, AT, (0, 0), moves=[move("x", L, (0, 0), (t, 0), (t + 0.12, ex * 0.7), (t + 0.36, ex), (t + 0.37, 0), (1, 0)), move("y", L, (0, 0), (t, 0), (t + 0.12, ey * 0.5), (t + 0.36, ey), (t + 0.37, 0), (1, 0)), move("alpha", L, (0, 0), (t, 0), (t + 0.02, 1), (t + 0.24, 0.8), (t + 0.35, 0), (1, 0))]))
write(__file__, [*stars(60, 5, 0.4), *bed, *shine, *flower, *pollen], ["#060A18", "#0A1428", "#060F1A"], [0, 0.5, 1], L, still=5.6)

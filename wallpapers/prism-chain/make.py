"""Writes live.json: on an optics table a pulse of light jumps from stone to stone and lights each of them, until the big one bursts into rays. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 8
CELL, AT = 2.4, (0.5, 0.60)
WIDE, UP, DOWN = 338, 96, 128
U = 40.0                                                         # pixels in one unit of the plate
G = Plate(WIDE, UP, DOWN, U, 2)
x, y = G.u, G.v
# the small stones, in the order of the light, and the big one (units, up is positive)
SMALL = [(-1.30, 1.50), (1.30, 1.18), (-1.30, 0.50), (1.32, 0.06), (-1.28, -0.62), (1.24, -1.12)]
BIG = (-0.10, -0.12)
BIGS, SMALLS = 1.20, 0.40
HUES = [0, 1, 2, 3, 4, 6]
START = (-4.6, 1.86)
# ---- the table: black metal with a grid of threaded holes, brass feet and rails
base = np.broadcast_to(rgb("#23252F"), (*x.shape, 3)) * (0.62 + 0.40 * rough(x * 34, y * 1.4, 2.0, 3) + 0.10 * rough(x * 2, y * 2))[..., None]
hx, hy = (np.modf(np.abs(x / 0.40 + 40))[0] - 0.5) * 0.40, (np.modf(np.abs(y / 0.40 + 40))[0] - 0.5) * 0.40
r = np.hypot(hx, hy)
base = np.where((r < 0.052)[..., None], rgb("#07080C"), np.where((r < 0.075)[..., None], rgb("#5A6070") * (0.5 + 1.4 * np.clip((hy - hx) / 0.08, 0, 1))[..., None], base))
glow_ = np.zeros((*x.shape, 3))


def foot(cx, cy, s):
    """A round brass plate with three screws under a stone; it throws a shadow."""
    global base
    r, a = np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx)
    sh = np.hypot(x - cx - 0.10 * s, y - cy + 0.14 * s)
    base = base * (1 - 0.65 * step(s * 1.18, s * 0.88, sh))[..., None]
    on = r < s
    metal = rgb("#B98A3E") * (0.55 + 0.5 * np.abs(np.cos(a * 2 + 0.6)) + 0.22 * np.sin(r * 160))[..., None]
    metal = np.where((np.abs(r - s * 0.95) < s * 0.05)[..., None], rgb("#F4D890") * (0.6 + 0.6 * np.clip(np.sin(a + 0.8), 0, 1))[..., None], metal)
    metal = np.where((r < s * 0.80)[..., None], rgb("#15161E") * (0.8 + 0.6 * rough(x * 20, y * 20))[..., None], metal)
    for k in range(3):
        g = math.radians(-90 + 120 * k)
        q = np.hypot(x - cx - s * 0.875 * math.cos(g), y - cy - s * 0.875 * math.sin(g))
        metal = np.where((q < s * 0.075)[..., None], rgb("#E8E8F0") * (0.5 + 0.5 * (np.abs((y - cy) - s * 0.875 * math.sin(g)) > 0.012))[..., None], metal)
    base = np.where(on[..., None], metal, base)


for cx, cy in SMALL:
    foot(cx, cy, SMALLS * 0.86)
foot(*BIG, 0.94)
fade_ = (step(2.40, 1.85, y) * step(-3.2, -2.5, y))[..., None]
dimmed = base.copy()
for cx, cy in SMALL:                                            # small stones, dark
    a, b = (x - cx) / SMALLS, (y - cy) / SMALLS
    d = tri(a, b)
    dimmed = np.where((d < 0)[..., None], glassy(d, np.broadcast_to(rgb("#4A5474"), (*x.shape, 3)) * (0.5 + 0.5 * step(-0.6, 0.6, a))[..., None], G.px / SMALLS), dimmed)
a, b = (x - BIG[0]) / BIGS, (y - BIG[1]) / BIGS
d = tri(a, b)
sleepy = glass(a, b)
gr = sleepy.mean(-1, keepdims=True)
dimmed = np.where((d < 0)[..., None], (gr * 0.55 + sleepy * 0.16) * np.array([0.7, 0.75, 1.0]), dimmed)
table = G.small(dimmed * 0.62 * fade_)
mask = table.max(-1) + G.grain(0.04) > 0.055
sheet = Sheet([(table, mask)], 60)
bench = sheet.cut(sheet.rows(table, mask, 0.03), CELL, 0.2, AT, (0, 0), G.hold)
unit = U * CELL
at_ = lambda p: (p[0] * unit, -p[1] * unit)
# ---- the way of the light: it needs a moment from stone to stone
stops = [START, *SMALL, BIG]
long = [math.dist(p, q) for p, q in zip(stops, stops[1:])]
T0, SPAN = 0.06, 0.40
times = [T0]
for d_ in long:
    times.append(times[-1] + SPAN * d_ / sum(long))
BOOM, OFF = times[-1], 0.90
pulses, beams = [], []
for i, (p, q) in enumerate(zip(stops, stops[1:])):
    (x0, y0), (x1, y1) = at_(p), at_(q)
    l_, g = math.hypot(x1 - x0, y1 - y0), math.degrees(math.atan2(y1 - y0, x1 - x0))
    c = "#FFFFFF" if i == 0 else ("#FF3A4C", "#FF8420", "#FFE02A", "#2FDB62", "#1FC6FF", "#9C3CFF")[HUES[i - 1] if HUES[i - 1] < 6 else 5]
    n_ = 2 if l_ < 200 else 3
    for w, al, col in ((3.4, 0.95, c),):
        for j in range(n_):
            a0, a1 = j / n_, (j + 1) / n_
            t = times[i] + (times[i + 1] - times[i]) * (a0 + 0.5 / n_)
            mx, my = x0 + (x1 - x0) * a0, y0 + (y1 - y0) * a0
            k = l_ / n_
            ca, sa = math.cos(math.radians(g)), math.sin(math.radians(g))
            pts = [(-sa * -w / 2, ca * -w / 2), (ca * k - sa * -w / 2, sa * k + ca * -w / 2), (ca * k - sa * w / 2, sa * k + ca * w / 2), (-sa * w / 2, ca * w / 2)]
            beams.append((i, w, t, poly([(round(a_ + mx, 1), round(b_ + my, 1)) for a_, b_ in pts]), col, al))
# pieces that come at the same time share a layer where they can: the wide and the narrow line stay apart
lines = [path(d_, col, 0.45, AT, alpha=al, moves=[move("alpha", L, (0, 0), (t - 0.004, 0), (t + 0.004, 1), (OFF, 0.75), (OFF + 0.05, 0), (1, 0), ease="line")]) for i, w, t, d_, col, al in beams]
head = []
for tail in range(4):
    lag = tail * 0.0035
    kx, ky = [(0, at_(START)[0]), (T0 + lag, at_(START)[0])], [(0, at_(START)[1]), (T0 + lag, at_(START)[1])]
    for t, s in zip(times[1:], stops[1:]):
        kx.append((t + lag, at_(s)[0]))
        ky.append((t + lag, at_(s)[1]))
    kx.append((1, at_(START)[0]))
    ky.append((1, at_(START)[1]))
    head.append(flash(AT, (0, 0), 1.6, (15, 11, 8, 6)[tail], "#FFFFFF", 0.7, [move("x", L, *kx, ease="line"), move("y", L, *ky, ease="line"), move("alpha", L, (0, 0), (T0, 1), (BOOM + lag, 1), (BOOM + lag + 0.004, 0), (1, 0), ease="line")], 0.95 - 0.18 * tail))
# ---- every stone lights up in its own color, with a hop
lit = []
S1 = Plate(48, 24, 24, U * SMALLS * 1.5)
for i, (cx, cy) in enumerate(SMALL):
    c = COLORS[HUES[i]]
    d = tri(S1.u, S1.v)
    p, m = S1.look(glassy(d, np.broadcast_to(c, (*d.shape, 3)) * (0.70 + 0.5 * step(-0.6, 0.6, S1.u) + 0.3 * np.exp(-np.hypot(S1.u, S1.v) ** 2 * 7))[..., None], S1.px, 0.05), d)
    s = Sheet([(p, m)], 40, keep=("#FFFFFF",))
    l, mid = loose(s, s.rows(p, m, 0.03), CELL / 1.5, 0.6, AT, at_((cx, cy)), S1.hold)
    t = times[i + 1]
    l["moves"] = [move("scale", L, (0, 1), (t, 1), (t + 0.012, 1.42), (t + 0.032, 0.94), (t + 0.05, 1), (1, 1)), move("alpha", L, (0, 0), (t - 0.002, 0), (t + 0.002, 1), (OFF, 1), (OFF + 0.05, 0), (1, 0), ease="line")]
    hexc = "#%02X%02X%02X" % tuple(int(255 * float(k_)) for k_ in np.clip(tone(c), 0, 1))
    lit.append(flash(AT, at_((cx, cy)), CELL, 54, hexc, 0.5, [move("alpha", L, (0, 0), (t - 0.002, 0), (t + 0.006, 1), (t + 0.06, 0.45), (OFF, 0.40), (OFF + 0.05, 0), (1, 0), ease="line")], 0.8))
    lit.append(l)
B = Plate(112, 56, 56, U * BIGS * 1.44)
p, m = B.look(glass(B.u, B.v), tri(B.u, B.v))
s = Sheet([(p, m)], 88, keep=("#FFFFFF",))
l, mid = loose(s, s.rows(p, m, 0.03), CELL / 1.44, 0.65, AT, at_(BIG), B.hold)
l["moves"] = [move("scale", L, (0, 1), (BOOM, 1), (BOOM + 0.02, 1.24), (BOOM + 0.05, 0.95), (BOOM + 0.075, 1.03), (BOOM + 0.10, 1), (1, 1)), move("alpha", L, (0, 0), (BOOM - 0.002, 0), (BOOM + 0.003, 1), (OFF, 1), (OFF + 0.05, 0), (1, 0), ease="line")]
rays = []
for i in range(7):
    c = ("#FF3A4C", "#FF8420", "#FFE02A", "#2FDB62", "#1FC6FF", "#2C66FF", "#9C3CFF")[i]
    for long_, al in ((215, 0.15), (182, 0.17), (140, 0.24)):
        d_ = "".join(ray(i * 360 / 14 + k * 180 + 8, long_, long_ * 0.13, 20) for k in (0, 1))
        rays.append(path(d_, c, 0.4, AT, at_(BIG), alpha=al, moves=[move("turn", L, (0, 0), (BOOM, 0), (OFF + 0.05, 62), (0.96, 0), (1, 0), ease="line"), move("scale", L, (0, 0.15), (BOOM, 0.15), (BOOM + 0.035, 1.08), (BOOM + 0.06, 1), (OFF, 1), (OFF + 0.05, 0.15), (1, 0.15)), move("alpha", L, (0, 0), (BOOM, 0), (BOOM + 0.004, 1), (OFF, 0.85), (OFF + 0.048, 0), (1, 0), ease="line")]))
pop = [flash(AT, at_(BIG), CELL, 118, "#FFFFFF", 0.8, [move("alpha", L, (0, 0), (BOOM - 0.002, 0), (BOOM + 0.002, 1), (BOOM + 0.03, 0), (1, 0), ease="line")]), path(outline(118, 2.4), "#FFFFFF", 0.8, AT, at_(BIG), moves=[move("scale", L, (0, 0.9), (BOOM, 0.9), (BOOM + 0.07, 1.75), (BOOM + 0.075, 0.9), (1, 0.9), ease="line"), move("alpha", L, (0, 0), (BOOM, 0), (BOOM + 0.002, 1), (BOOM + 0.068, 0), (1, 0), ease="line")])]
layers = [*bench, *rays, *lines, *lit, *pop, *head]
layers.insert(len(layers) - 6, l)
write(__file__, [*layers, path(rect(-2000, DOWN * CELL - 2, 4000, 2000), "#06070B", 0.2, AT)], ["#06070B", "#0A0B12", "#06070B"], [0, 0.5, 1], L, still=5)

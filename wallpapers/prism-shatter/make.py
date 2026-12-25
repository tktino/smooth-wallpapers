"""Writes live.json: the stone cracks, bursts into splinters that float in slow motion, and snaps back together. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 12
CELL, AT, K = 5 / 3, (0.5, 0.63), 98.0
BOOM, SNAP = 0.27, 0.80
P = Plate(136, 68, 68, K)
u, v = P.u, P.v
pic, mask = P.look(glass(u, v), tri(u, v))
H, W = mask.shape
# ---- where it breaks: cells around points that keep some distance
spots = [(float(chance(i, 1.0) - 0.5) * 1.3, float(chance(i, 2.0) - 0.5) * 1.3) for i in range(400)]
spots = [s for s in spots if tri(np.array(s[0]), np.array(s[1])) < -0.03][:26]
x = (np.arange(W) + 0.5 - W / 2) / K
y = (68 - np.arange(H) - 0.5) / K
X, Y = np.meshgrid(x, y)
for _ in range(3):
    near = np.argmin([np.hypot(X - a, (Y - b)) for a, b in spots], 0)
    spots = [(float(X[mask & (near == i)].mean()), float(Y[mask & (near == i)].mean())) if (mask & (near == i)).any() else s for i, s in enumerate(spots)]
wob = (rough(X * 7, Y * 7, 3.0) - 0.5) * 0.10
near = np.argmin([np.hypot(X + wob - a, Y - wob - b) * (0.9 + 0.2 * float(chance(i, 9.0))) for i, (a, b) in enumerate(spots)], 0)
pieces = []
for i in range(len(spots)):
    on = mask & (near == i)
    if on.sum() < 20:
        continue
    pad = np.pad(on, 1)
    lit = on & ~(pad[:-2, 1:-1] & pad[1:-1, :-2])                # its upper and left edges catch the light
    low = on & ~(pad[2:, 1:-1] & pad[1:-1, 2:]) & ~lit
    gleam = np.clip(1 - np.abs((X - spots[i][0]) * 0.6 + (Y - spots[i][1]) - 0.03) / 0.035, 0, 1) * 0.35
    c = pic + (1 - pic) * gleam[..., None]
    c = np.where(lit[..., None], c + (1 - c) * 0.72, np.where(low[..., None], c * 0.62, c))
    pieces.append((i, c, on))
sheet = Sheet([(pic, mask)] + [(c, on) for _, c, on in pieces], 90, keep=("#FFFFFF",))
rest = [move("alpha", L, (0, 1), (BOOM, 0), (SNAP, 1), (1, 1), ease="step")]
gone = [move("alpha", L, (0, 0), (BOOM, 1), (SNAP, 0), (1, 0), ease="step")]
layers = sheet.cut(sheet.rows(pic, mask, 0.03), CELL, 0.5, AT, (0, 0), P.hold, moves=rest)
shards = []
for n_, (i, c, on) in enumerate(pieces):
    l, (mx, my) = loose(sheet, sheet.rows(c, on, 0.03), CELL, 0.55 + 0.3 * float(chance(i, 5.0)), AT, (0, 0), P.hold)
    a, b = float(chance(i, 3.0)), float(chance(i, 4.0))
    r = math.hypot(mx, my) + 1
    out = 14 + 50 * a + r * 0.85
    dx, dy = mx / r * out + mx * 0.35 + (b - 0.5) * 26, my / r * out * 0.92 + my * 0.45 + (a - 0.5) * 24
    dx, dy = max(-168 - mx, min(168 - mx, dx)), max(-222 - my, min(178 - my, dy))
    twist, near_ = (a - 0.5) * 230, 0.72 + 0.85 * b
    keys = {"x": [(0, 0), (BOOM, 0)], "y": [(0, 0), (BOOM, 0)], "turn": [(0, 0), (BOOM, 0)], "scale": [(0, 1), (BOOM, 1)]}
    for q in (0.02, 0.045, 0.08, 0.13, 0.20, 0.30, 0.42, 0.56, 0.70, 0.84, 1.0):
        t = BOOM + (SNAP - 0.065 - BOOM) * q
        e = 1 - math.exp(-7.5 * q)
        s = e * (0.90 + 0.10 * q)
        keys["x"].append((t, dx * s + 5 * math.sin(q * 5 + i) * q))
        keys["y"].append((t, dy * s + 9 * math.sin(q * 6 + i * 2) * q))
        keys["turn"].append((t, twist * (0.45 * e + 0.55 * q)))
        keys["scale"].append((t, 1 + (near_ - 1) * e))
    for q in (0.35, 0.6, 0.8, 1.0):
        t = SNAP - 0.065 + 0.065 * q
        k = 1 - q ** 3
        for w, base in (("x", 0), ("y", 0), ("turn", 0), ("scale", 1)):
            end = keys[w][12][1]
            keys[w].append((t, base + (end - base) * k))
    for w, base in (("x", 0), ("y", 0), ("turn", 0), ("scale", 1)):
        keys[w].append((1, base))
    l["moves"] = [move(w, L, *k, ease="line") for w, k in keys.items()] + gone
    shards.append(l)
# ---- the cracks run through it just before
edge = np.zeros((H, W), bool)
edge[:, 1:] |= near[:, 1:] != near[:, :-1]
edge[1:] |= near[1:] != near[:-1]
edge &= mask
first = edge & (np.hypot(X - 0.1, Y + 0.1) < 0.33)
cracks = [pixels(["".join("x" if q else "." for q in r) for r in e], {"x": "#FFFFFF"}, CELL, 0.52, AT, (0, 0), P.hold, moves=[move("alpha", L, (0, 0), (t, 0), (t + 0.004, 0.95), (BOOM, 1), (BOOM + 0.004, 0), (1, 0), ease="line")]) for e, t in ((first, BOOM - 0.085), (edge & ~first, BOOM - 0.035))]
# ---- light: always a little, a lot when it bursts, in the colors of the stone
BIG = 3.3
G = Plate(243, 104, 76, K * CELL / BIG)
c, k = spill(G.u, G.v, 0.62)
c2 = wheel(np.arctan2(G.v, G.u) / 6.28319 + 0.12)
air = 0.6 + 0.8 * rough(G.u * 1.4 + 3, G.v * 1.4 + 1, 2.0)
fall = (np.clip((2.09 - G.v) / 0.6, 0, 1) * np.clip((G.v + 1.53) / 0.5, 0, 1))
calm = dust(G, c * (k * 0.40 * air * fall)[..., None], 0.12, 0.10)
r = np.hypot(G.u, G.v)
rays = 0.35 + 0.65 * np.clip(rough(np.cos(np.arctan2(G.v, G.u)) * 5 + 9, np.sin(np.arctan2(G.v, G.u)) * 5 + 9, 1.0) * 2.6 - 0.8, 0, 1)
wild = dust(G, c2 * (np.exp(-(r / 1.05) ** 2) * 0.55 * rays * fall)[..., None], 0.17, 0.16)
glow_ = Sheet([calm, wild], 30)
light = glow_.cut(glow_.rows(*calm, 0.05), BIG, 0.2, AT, (0, 0), G.hold)
light += glow_.cut(glow_.rows(*wild, 0.05), BIG, 0.21, AT, (0, 0), G.hold, lap=0, moves=[move("alpha", L, (0, 0), (BOOM - 0.09, 0), (BOOM - 0.005, 0.30), (BOOM + 0.012, 1), (BOOM + 0.10, 0.62), (SNAP - 0.07, 0.40), (SNAP - 0.01, 0.12), (SNAP + 0.012, 1), (SNAP + 0.09, 0), (1, 0), ease="line")])
rings = []
for t, d in ((BOOM, 1), (SNAP, 0.72)):
    for j, col in enumerate(("#FFFFFF", "#7FE0FF", "#FF8AD0")):
        a = t + j * 0.010
        rings.append(path(outline(100, 1.6 + 0.7 * (j == 0)), col, 0.5, AT, moves=[move("scale", L, (0, 0.9), (a, 0.9), (a + 0.03, 1.35 * d + 0.3), (a + 0.075, 1.85 * d), (a + 0.085, 0.9), (1, 0.9), ease="line"), move("alpha", L, (0, 0), (a, 0), (a + 0.003, 0.9 - 0.2 * j), (a + 0.05, 0.25), (a + 0.07, 0), (1, 0), ease="line")]))
pop = [flash(AT, (0, 0), CELL, 105, "#FFFFFF", 0.9, [move("alpha", L, (0, 0), (t - 0.004, 0), (t, 0.95), (t + 0.022, 0), (1, 0), ease="line")]) for t in (BOOM, SNAP)]
specks = []
for i in range(9):
    a = i * 2.4 + 0.5
    r = 120 + 50 * float(chance(i, 8.0))
    ex, ey = math.cos(a) * r, max(-215, min(165, math.sin(a) * r))
    specks.append(pixels(["x"], {"x": ("#FFFFFF", "#FFE070", "#70E8FF", "#FF80C0")[i % 4]}, CELL * 1.4, 0.8, AT, (0, 0), moves=[move("x", L, (0, 0), (BOOM, 0), (BOOM + 0.05, ex * 0.6), (BOOM + 0.18, ex), (SNAP - 0.08, ex * 1.06), (SNAP, 0), (1, 0)), move("y", L, (0, 0), (BOOM, 0), (BOOM + 0.05, ey * 0.6), (BOOM + 0.18, ey), (SNAP - 0.08, ey + 14), (SNAP, 0), (1, 0)), move("alpha", L, (0, 0), (BOOM, 0), (BOOM + 0.01, 1), (BOOM + 0.25, 0.5), (SNAP - 0.10, 0.9), (SNAP, 0), (1, 0))]))
core = [flash(AT, (0, 0), CELL, r_, c_, 0.45, [move("alpha", L, (0, 0), (BOOM, 0), (BOOM + 0.05, a_), (SNAP - 0.08, a_ * 0.8), (SNAP, 1), (SNAP + 0.01, 0), (1, 0), ease="line"), move("scale", 2, 1, 1.12, 1)]) for r_, c_, a_ in ((64, "#7A50F0", 0.5), (40, "#FF9AE0", 0.6), (22, "#FFFFFF", 0.95))]
write(__file__, [*light, *core, *layers, *cracks, *shards, *rings, *specks, *pop], ["#08060F", "#0C0A1C", "#100C24", "#08060F"], [0, 0.45, 0.65, 1], L, still=6.2)

"""Writes live.json: Dussehra: the great paper and bamboo figure of ten heads on the festival ground, and one burning arrow on its way. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.78), (0, 1.7, 17), 0, 31, 205, 125)
FIELD, ROBE, CHEST, SKIN, HEAD, CROWN, BLADE, FENCE, TORCH, HAIR, PALMTREE = range(11)
Z0 = -1.0
HEADS = [(0.0, 0.0, 0.60)] + [(s * (0.66 + 0.47 * i), -0.10 * (i + 1), 0.36) for i in range(4) for s in (-1, 1)] + [(2.54, -0.50, 0.36)]
HY = 5.05


def parts(x, y, z):
    yield y - 0.05 * rough(x * 1.2, z * 1.2, 2.0), FIELD
    X, Z = x, z - Z0
    s = np.abs(X)
    q, a = np.hypot(X, Z), np.arctan2(Z, X)
    # the robe: a wide frame of bamboo, covered with paper
    yield np.maximum(np.hypot(X, Z * 1.4) - 1.42 + 0.30 * np.clip(y / 2.5, 0, 1) - 0.05 * np.abs(np.sin(a * 9)) + 0.25 * step(2.0, 2.55, y), np.abs(y - 1.40) - 1.18) * 0.7, ROBE
    chest = ball(X, y - 3.35, Z, 1.18, 1.05, 0.70)
    yield np.maximum(chest, 2.45 - y), CHEST
    arm = np.minimum(stick(s, y, Z, (0.98, 3.90, 0), (1.72, 3.05, 0.22), 0.27, 0.21), stick(s, y, Z, (1.72, 3.05, 0.22), (1.62, 2.15, 0.75), 0.20, 0.15))
    arm = np.minimum(arm, ball(s - 1.62, y - 2.02, Z - 0.80, 0.19))
    arm = np.minimum(arm, stick(X, y, Z, (0, 4.1, 0), (0, 4.7, 0), 0.30, 0.26))
    yield arm, SKIN
    h, c, hr = None, None, None
    for i, (hx, hz, r) in enumerate(HEADS):
        U, W = X - hx, Z - hz
        yy = y - HY + (0.12 if i else 0.0)
        e = ball(U, yy, W, r * 0.82, r, r * 0.80)
        e = np.minimum(e, ball(U, yy + r * 0.08, W - r * 0.80, r * 0.12, r * 0.18, r * 0.15))
        e = np.minimum(e, ball(np.abs(U) - r * 0.82, yy, W, r * 0.12, r * 0.22, r * 0.12))
        h = e if h is None else np.minimum(h, e)
        rr = np.hypot(U, W)
        t = np.arctan2(W, U)
        e = turned(rr, yy - r * 0.52, [(0, r * 0.76), (r * 0.16, r * 0.84), (r * 0.30, r * 0.74), (r * 0.62, r * 0.52), (r * 0.95, r * 0.24), (r * 1.10, r * 0.28), (r * 1.24, r * 0.10), (r * 1.45, r * 0.03)])
        c = e if c is None else np.minimum(c, e)
        e = np.maximum(np.maximum(np.hypot(U, W + r * 0.25) - r * 0.86, np.abs(yy - r * 0.05) - r * 0.45), W - r * 0.05)
        hr = e if hr is None else np.minimum(hr, e)
        e = np.minimum(ball(np.abs(U) - r * 0.84, yy + r * 0.32, W, r * 0.13), 9)
        c = np.minimum(c, e)
    yield hr, HAIR
    yield h, HEAD
    col = np.minimum(np.maximum(np.abs(np.hypot(X, (y - 4.28) * 1.4) - 0.62) - 0.07, np.abs(Z - 0.42) - 0.22), np.maximum(np.hypot(X, Z * 1.35) - 1.22, np.abs(y - 2.52) - 0.11))
    col = np.minimum(col, np.minimum(np.maximum(np.abs(np.hypot(s - 1.10, Z) - 0.25) - 0.06, np.abs(y - 3.72) - 0.08), ball(s - 1.0, y - 4.02, Z, 0.36, 0.17, 0.36)))
    col = np.minimum(col, ball(X, y - 3.30, Z - 0.66, 0.22, 0.22, 0.10))
    yield np.minimum(c, col), CROWN
    # a paper sword and a shield
    U, V_ = spin(X - 1.62, y - 2.1, -14)
    b = np.maximum(np.maximum(np.abs(U - 0.10 * np.sin(np.clip(V_ / 2.0, 0, 1) * 3)) - 0.13 * np.clip((2.05 - V_) / 0.6, 0, 1), np.abs(Z - 0.82) - 0.035), np.maximum(0.1 - V_, V_ - 2.05)) * 0.8
    yield b, BLADE
    yield np.minimum(box(U, V_ - 0.10, Z - 0.82, 0.28, 0.045, 0.07, 0.02), np.maximum(ball(X + 1.78, y - 2.1, Z - 0.98, 0.56, 0.56, 0.16), -(Z - 0.92))), CROWN
    # a bamboo fence, torches, far trees
    f = np.minimum(box(x, np.abs(y - 0.52) - 0.24, z - 3.0, 20, 0.035, 0.035, 0.02), np.maximum(np.hypot(np.abs(np.modf(np.abs(x + 30.45) / 0.9)[0] - 0.5) * 0.9, z - 3.05) - 0.055, y - 1.0 - 0.06 * np.sin(np.floor(np.abs(x + 30.45) / 0.9) * 2.0)))
    f = np.minimum(f, np.maximum(np.abs(np.abs(np.modf(np.abs(x + 30.45) / 0.9)[0] - 0.5) * 0.9 - (y - 0.28) * 0.94) * 0.7 - 0.022, np.maximum(np.abs(z - 3.02) - 0.02, np.abs(y - 0.52) - 0.24)))
    yield f, FENCE
    t = None
    for a_ in (-2.75, 2.75, -6.2, 6.2):
        e = np.minimum(np.maximum(np.hypot(x - a_, z - 3.6) - 0.045, np.abs(y - 0.85) - 0.85), turned(np.hypot(x - a_, z - 3.6), y - 1.62, [(0, 0.05), (0.10, 0.10), (0.24, 0.14), (0.26, 0.13)]))
        t = e if t is None else np.minimum(t, e)
    yield t, TORCH


def surface(p, n, m):
    x, y, z = p.T
    X, Z = x, z - Z0
    base = np.stack([rgb(c) for c in ("#8A6E4A", "#C8203A", "#2E3EA0", "#C87A44", "#D08A50", "#F0B840", "#D8DCE8", "#C89A58", "#7A5234", "#1E1418", "#3E5A44")])[m].copy()
    f = m == FIELD
    base = np.where(f[:, None], mix(rgb("#9A7C54"), rgb("#6A7A44"), step(0.46, 0.60, rough(x * 0.8, z * 0.8, 3.0))) * (0.72 + 0.45 * rough(x * 6, z * 6) + 0.1 * chance(np.floor(x * 20), np.floor(z * 10)))[:, None], base)
    r = m == ROBE
    a = np.arctan2(Z, X)
    strip = np.floor(a / 6.28319 * 18 + 36) % 3
    base = np.where(r[:, None], np.where((strip == 0)[:, None], rgb("#D82A3E"), np.where((strip == 1)[:, None], rgb("#F4B42E"), rgb("#2E8A5E"))), base)
    zig = np.abs(np.modf(np.abs(a / 6.28319 * 36 + 72))[0] - 0.5) * 2
    band = r & ((np.abs(y - 0.55) < 0.05) | (np.abs(y - 0.78 - 0.13 * zig) < 0.035) | (np.abs(y - 1.75) < 0.04) | (y < 0.40) & (zig < 0.5))
    base = np.where(band[:, None], rgb("#FFF0C0"), base)
    c = m == CHEST
    d = np.abs(np.modf(np.abs(x + 9) / 0.30)[0] - 0.5) + np.abs(np.modf(np.abs(y) / 0.30)[0] - 0.5)
    base = np.where(c[:, None], np.where((np.abs(d - 0.42) < 0.07)[:, None], rgb("#F4C040"), np.where((d < 0.12)[:, None], rgb("#E83A4A"), rgb("#3444A8"))), base)
    h = m == HEAD
    for i, (hx, hz, s) in enumerate(HEADS):
        U, V_ = (X - hx) / s, (y - HY + (0.12 if i else 0.0)) / s
        on = h & (np.abs(X - hx) < s * 0.98) & (np.abs(Z - hz) < s * 1.05) & (Z - hz > 0)
        A = np.abs(U)
        eye = np.hypot((A - 0.34) / 0.20, (V_ - 0.16) / 0.115) < 1
        ball_ = np.hypot(A - 0.32, V_ - 0.15) < 0.075
        brow = (np.abs(V_ - 0.36 - 0.22 * (A - 0.30)) < 0.05) & (A > 0.10) & (A < 0.60)
        stache = (np.abs(V_ + 0.32 + 0.16 * np.sin(A * 6.5) - 0.42 * np.clip(A - 0.42, 0, 1)) < 0.075 * (1.1 - A)) & (A < 0.68)
        lip = (np.hypot(U / 0.24, (V_ + 0.52) / 0.075) < 1)
        teeth = (np.abs(V_ + 0.505) < 0.022) & (A < 0.17)
        mark = (A < 0.05) & (np.abs(V_ - 0.43) < 0.11)
        skin = rgb("#D88E54" if i % 3 != 1 else "#C87A48")
        v = np.where(eye[:, None], np.where(ball_[:, None], rgb("#1E1014"), rgb("#FFF6E8")), np.where((brow | stache)[:, None], rgb("#1E1014"), np.where(teeth[:, None], rgb("#FFF6E8"), np.where((lip | mark)[:, None], rgb("#D01E2E"), skin))))
        base = np.where(on[:, None], v, base)
    k = m == CROWN
    gem = k & (chance(np.floor(x * 7), np.floor(y * 7)) < 0.12)
    base = np.where(gem[:, None], np.where((chance(np.floor(x * 7), np.floor(y * 7), 4.0) < 0.5)[:, None], rgb("#E02A44"), rgb("#2AA890")), base)
    w = m == FENCE
    base = np.where(w[:, None], base * (0.75 + 0.5 * rough(x * 9, y * 9, z * 9, 2))[:, None], base)
    return dict(base=base, metal=(k & ~gem) * 0.55 + (m == BLADE) * 0.6, gloss=(m == CHEST) * 0.2, thin=r * 0.2)


sky = fade([(0, "#F09060"), (0.12, "#C86A78"), (0.35, "#5E4488"), (1, "#1A1848")])
scene = Scene(parts, surface, [((-22, -0.02, -14), (22, 0.12, 14.5)), ((-3.2, 0, -2.4), (3.4, 6.7, 0.6)), ((-20, 0, 2.8), (20, 1.95, 3.9))], sky, sun=(-0.35, 0.55, 0.62), warm="#FFC898", bright=0.72, cool="#7C78C8", dim=0.62, lamps=[((-2.75, 2.1, 3.8), "#FFA850", 2.4), ((2.75, 2.1, 3.8), "#FFA850", 2.4), ((0, 1.2, 4.5), "#FFB468", 1.6)], steps=120)


def back(o, d):
    x, y, ok = far_away(d)
    a = ok & (y < 2.6 + 3.0 * rough(x * 0.35, 2.0) + 1.2 * rough(x * 1.4, 5.0))
    lamp = ok & (np.hypot(np.modf(np.abs(x + 60) / 1.5)[0] - 0.5, (y - 1.2 - 0.30 * np.sin(x * 2.1)) * 1.5) < 0.13)
    return layer([(rgb("#5A3E6A"), ok & (y < 4.5 + 2.5 * rough(x * 0.10, 7.0))), (rgb("#33284E") * (0.8 + 0.4 * rough(x, y))[:, None], a), (rgb("#FFD070") * 1.1, lamp), (rgb("#7A6448"), ok & (y < -3))])


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)

# ---- the arrow: it flies in from the left below, a flame at its tip, and strikes once in every round
def arrow_rows():
    w, h = 40, 26
    g = [["."] * w for _ in range(h)]
    for i in range(34):
        x, y = 3 + i, 22 - round(i * 0.48)
        g[y][x] = "s"
        g[y + 1][x] = "d"
    for i in range(7):
        x, y = 3 + i, 22 - round(i * 0.48)
        g[y - 2][max(0, x - 1)] = g[y - 1][x - 1] = "f"
        g[min(h - 1, y + 2)][x + 1] = g[min(h - 1, y + 3)][x + 1] = "f"
    return ["".join(r) for r in g]


fly = [move("x", 12, (0, -215), (0.13, 0), (1, 0), ease="line"), move("y", 12, (0, 103), (0.13, 0), (1, 0), ease="line"), move("alpha", 12, (0, 1), (0.13, 1), (0.16, 0), (0.97, 0), (0.98, 0), (1, 0))]
tx, ty = shot.spot(-0.1, 3.25, 0)
ax, ay = tx - 34, ty + 17
arrow = [pixels(arrow_rows(), {"s": "#E8B878", "d": "#8A5A34", "f": "#FF6A5A"}, 1.3, 0.72, shot.at, (round(ax, 1), round(ay, 1)), moves=[move("x", 12, (0, -235), (0.13, 0), (1, 0), ease="line"), move("y", 12, (0, 112), (0.13, 0), (1, 0), ease="line"), move("alpha", 12, (0, 0), (0.015, 1), (0.125, 1), (0.14, 0), (1, 0))])]
from paint import tongue
flame = frames([tongue(l, t, 5.0, h=23) for l, t in ((0, 19), (0.8, 17), (0.2, 21), (-0.8, 18))], {"r": "#E8622A", "o": "#FF9A32", "y": "#FFD25A", "w": "#FFF6D2"}, 1.0, 1.0, 0.73, shot.at, (round(tx - 8, 1), round(ty + 6, 1)), (0.5, 1), moves=[move("x", 12, (0, -235), (0.13, 0), (1, 0), ease="line"), move("y", 12, (0, 112), (0.13, 0), (1, 0), ease="line")])
shown = [move("alpha", 12, (0, 0), (0.015, 1), (0.125, 1), (0.14, 0), (1, 0))]
for l in flame:
    l["moves"] += shown
# where it strikes: a glow in the chest that spreads and dies, sparks that rise
burst = []
for i, (r_, c_) in enumerate(((24, "#FFF4C8"), (40, "#FFD060"), (62, "#FF9A3A"))):
    n_ = int(r_ / 1.7)
    X, Y = np.meshgrid(np.arange(-n_, n_ + 1), np.arange(-n_, n_ + 1))
    v = 1 - np.hypot(X, Y) / n_ + (np.tile(BAYER, (n_, n_))[:2 * n_ + 1, :2 * n_ + 1] - 0.5) * 0.9
    burst.append(pixels(["".join("x" if q > 0.48 else "." for q in r) for r in v], {"x": c_}, shot.cell, 0.71, shot.at, (round(tx, 1), round(ty, 1)), alpha=0.85, moves=[move("alpha", 12, (0, 0), (0.128, 0), (0.15 + i * 0.012, 1), (0.30 + i * 0.05, 0.35), (0.46, 0), (1, 0))]))
sparks = []
for i in range(18):
    a, b = float(chance(i, 2.0)), float(chance(i, 5.0))
    sparks.append(pixels(["x"] if i % 3 else ["xx"], {"x": ("#FFD070", "#FF9A40", "#FFF0B0")[i % 3]}, shot.cell, 0.74, shot.at, (round(tx - 20 + 40 * a, 1), round(ty, 1)), moves=[move("y", 12, (0, 0), (0.13, 0), (0.42, -70 - 60 * b), (1, -70 - 60 * b)), move("x", 12, (0, 0), (0.13, 0), (0.42, (a - 0.5) * 150), (1, (a - 0.5) * 150)), move("alpha", 12, (0, 0), (0.13, 0), (0.15, 1), (0.30, 0.8), (0.42, 0), (1, 0))]))
torch = []
for i, a in enumerate((-2.75, 2.75, -6.2, 6.2)):
    x, y = shot.spot(a, 1.82, 3.6)
    torch += burning(shot.at, (round(x, 1), round(y, 1)), shot.cell * 0.9, 1.1, i * 0.29 % 1, 0.7, 1.0)
lights = halo(shot.at, [(*shot.spot(a, 2.1, 3.6), 74) for a in (-2.75, 2.75)], "#FFA850", 0.36, every=3, depth=0.6, levels=3)
write(__file__, [*stars(120, 8, 0.45), *layers, *lights, *torch, *burst, *arrow, *flame, *sparks, shot.under("#6E5A3C")], ["#16163E", "#3E3270", "#9A5A80", "#F09060"], [0, 0.34, 0.58, 0.76], L, still=1)

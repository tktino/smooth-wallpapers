"""Writes live.json: an old sword in a mossy rock, in a clearing with light from above; motes, butterflies, a blade that gleams. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 2.4, 13), 0, 38, 215, 95)
GROUND, ROCK, STEEL, GOLD, GRIP, GEM, BARK, LEAF, FERN, CAP, STEM = range(11)
TRUNKS = [(-3.0, -2.6, 0.42), (3.1, -2.4, 0.46), (-4.6, -1.0, 0.55), (4.7, -0.8, 0.60), (-1.7, -4.4, 0.34), (1.9, -4.6, 0.36), (-0.75, -5.6, 0.30), (-5.9, -3.4, 0.5), (6.0, -3.2, 0.5)]
FERNS = [(-1.55, 0.85), (1.70, 0.70), (-2.55, 1.35), (2.70, 1.45), (0.85, 1.55), (-0.75, 1.65)]
CAPS = [(-1.05, 1.25, 0.15), (-1.30, 1.45, 0.10), (1.28, 1.35, 0.13), (1.02, 1.05, 0.09), (2.15, 1.10, 0.14)]


def parts(x, y, z):
    lift = 0.16 * (rough(x * 0.7, z * 0.7) - 0.5) + 0.05 * (rough(x * 6, z * 6) - 0.5) + 0.10 * np.exp(-(x * x + z * z) * 0.4)
    yield (y - lift) * 0.8, GROUND
    r = np.minimum(ball(x, y - 0.30, z, 1.10, 0.86, 0.85), ball(x + 0.55, y - 0.15, z - 0.25, 0.75, 0.52, 0.62))
    r = np.maximum(melt(r, ball(x - 0.75, y - 0.10, z - 0.10, 0.62, 0.44, 0.60), 0.12), y - 1.10 - 0.10 * x)
    yield (r + 0.20 * (rough(x * 2.4, y * 2.4, z * 2.4, 4) - 0.5) + 0.04 * np.abs(np.sin(x * 5 + y * 3))) * 0.6, ROCK
    # the sword, a little aslant
    X, Y = spin(x - 0.02, y - 1.05, -5)
    w = np.interp(Y, [-0.4, 1.55], [0.095, 0.135])
    yield np.maximum(np.maximum(np.abs(X) + np.abs(z) * 2.6 - w, np.abs(Y - 0.6) - 0.96) * 0.35, -np.maximum(np.abs(X) - 0.02, 0.036 - np.abs(z)) * 0.5), STEEL
    g = np.maximum(np.hypot(Y - 1.62 + 0.10 * X * X * 3, z) - 0.065, np.abs(X) - 0.52)
    g = np.minimum(np.minimum(g, ball(np.abs(X) - 0.53, Y - 1.55, z, 0.095)), ball(X, Y - 2.20, z, 0.135, 0.12, 0.10))
    yield g * 0.8, GOLD
    yield np.maximum(np.hypot(X, z) - 0.074 - 0.012 * np.sin(Y * 60 + np.arctan2(z, X)), np.abs(Y - 1.88) - 0.24) * 0.8, GRIP
    yield np.minimum(ball(X, Y - 1.62, z - 0.05, 0.075), ball(X, Y - 2.20, z - 0.07, 0.06)), GEM
    b = None
    for a, c, s in TRUNKS:
        an = np.arctan2(z - c, x - a)
        e = np.hypot(x - a, z - c) - s * (1 + 0.10 * np.sin(an * 5 + y)) - 0.34 * np.exp(-np.clip(y, 0, 9) * 2.6) * (1 + 0.6 * np.sin(an * 4 + a))
        b = e if b is None else np.minimum(b, e)
    yield b * 0.7, BARK
    f = None                                                     # ferns: fronds that bow outward
    for i, (a, c) in enumerate(FERNS):
        u, v = x - a, z - c
        r_, an = np.hypot(u, v), np.arctan2(v, u)
        k = np.modf(an / 6.28319 * 9 + 20 + i * 0.3)[0] - 0.5
        h = 0.62 * np.sin(np.clip(r_ / 0.72, 0, 1) * 2.5) * 0.85
        wide = 0.13 * np.sin(np.clip(r_ / 0.74, 0, 1) * 3.0) * (0.55 + 0.45 * np.abs(np.sin(r_ * 48)))
        e = np.maximum(np.maximum(np.abs(k) * 6.28319 / 9 * r_ - wide, np.abs(y - 0.06 - h) - 0.012 - 0.02 * r_), r_ - 0.72) * 0.45
        f = e if f is None else np.minimum(f, e)
    yield f, FERN
    for a, c, s in CAPS:
        r_ = np.hypot(x - a, z - c)
        yield np.maximum(ball(x - a, y - s * 2.0, z - c, s * 1.25, s * 0.95, s * 1.25), s * 1.85 - y), CAP
        yield tube(r_, y - s, s * 0.34, s * 1.1), STEM


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#4A7A3E", "#8A8C90", "#D4E0EC", "#E8B84A", "#C84A3A", "#4AC8E8", "#6A5240", "#4A8A46", "#5AA84A", "#D8483C", "#F0E4CC"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    emit = np.zeros_like(base)
    g = m == GROUND
    c = mix(rgb("#3A6A3A"), rgb("#8AB84E"), np.clip(rough(x * 2.6, z * 2.6) * 1.4 - 0.2, 0, 1)) * (0.75 + 0.5 * chance(np.floor(x * 18), np.floor(z * 9)))[:, None]
    lit = chance(np.floor(x * 15), np.floor(z * 11)) < 0.045
    c = np.where((lit & (np.hypot(x, z) > 1.2))[:, None], np.stack([rgb(q) for q in ("#FFFFFF", "#C8A8F0", "#FFE07A")])[(chance(np.floor(x * 15), 3.0) * 3).astype(int) % 3], c)
    base = np.where(g[:, None], c, base)
    s = m == ROCK
    q = rough(x * 3, y * 3, z * 3)
    c = rgb("#8E9098") * (0.62 + 0.75 * q)[:, None] * np.where(np.abs(rough(x * 1.6 + 5, y * 1.6, z * 1.6) - 0.5) < 0.012, 0.55, 1)[:, None]
    moss = n[:, 1] + (q - 0.5) * 1.6 > 0.62
    c = np.where(moss[:, None], mix(rgb("#4E7E34"), rgb("#96C04E"), rough(x * 11, y * 11, z * 11)), c)
    base = np.where(s[:, None], c, base)
    b = m == BARK
    base = np.where(b[:, None], base * (0.50 + 0.95 * rough(np.arctan2(z + 3, x) * 40, y * 1.4, 0.0, 3))[:, None], base)
    base = np.where((b & (rough(x * 2, y * 1.5, z * 2) + 0.30 * np.exp(-np.clip(y, 0, 9) * 0.8) + 0.25 * (rough(x * 7, y * 7, z * 7) - 0.5) > 0.70))[:, None], rgb("#5E8E46") * (0.5 + 0.8 * rough(x * 9, y * 9, z * 9))[:, None], base)
    f = m == FERN
    base = np.where(f[:, None], mix(rgb("#3E8A3E"), rgb("#A8DC5E"), np.clip(y * 1.6, 0, 1)), base)
    k = m == CAP
    dots = k & (chance(np.floor(x * 14), np.floor(y * 14), np.floor(z * 14)) < 0.16)
    base = np.where(dots[:, None], rgb("#FFF4E4"), base)
    X, Y = spin(x - 0.02, y - 1.05, -5)
    st = m == STEEL
    runes = st & (np.abs(X) < 0.035) & (np.modf(np.abs(Y * 6 + 9))[0] < 0.62) & (Y > 0.15) & (Y < 1.4) & (chance(np.floor(X * 60), np.floor(Y * 42)) < 0.55)
    emit = np.where(runes[:, None], rgb("#7AE8FF") * (0.9 if NIGHT else 0.35), emit)
    emit = np.where((m == GEM)[:, None], rgb("#4AD8F8") * 0.6, emit)
    return dict(base=base, emit=emit, metal=st * 0.75 + (m == GOLD) * 0.8, gloss=st * 0.9 + (m == GOLD) * 0.8 + (m == GEM) * 0.9, thin=f * 0.5)


scene = Scene(parts, surface, [((-8.6, -0.3, -6.4), (8.6, 7.4, 2.5)), ((-8.6, -0.3, 2.4), (8.6, 0.35, 8.0))], fade([(0, "#4A7A86"), (0.4, "#24505E"), (1, "#0E2A36")]), sun=(-0.30, 0.86, 0.42), warm="#C8E8E0" if NIGHT else "#FFF4D0", bright=0.95, cool="#3E7088", dim=0.62, lamps=[((0.3, 2.9, 1.6), "#D8F4F0", 2.6)])
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away


def back(o, d):                                                  # the wood goes on and on, paler and paler, and thins out above
    x, y, ok = far_away(d)
    out = [(np.broadcast_to(far("#2E6674" if NIGHT else "#B8DCC8"), (len(x), 3)).copy(), ok)]
    for k, (w, c) in enumerate(((3.6, "#28586A" if NIGHT else "#A0CCB4"), (4.6, "#204A5C" if NIGHT else "#82B898"), (6.0, "#183C4C" if NIGHT else "#649E7A"))):
        i = np.floor(x / w + k * 0.37)
        f = (x / w + k * 0.37 - i - 0.5) * w
        thick = (0.22 + 0.10 * k) * (0.7 + 0.7 * chance(i, k))
        out.append((np.broadcast_to(far(c), (len(x), 3)).copy(), ok & (np.abs(f - 0.12 * np.sin(y * 0.4 + i) - (chance(i, k, 2.0) - 0.5) * w * 0.4) < thick + 0.4 * np.exp(-np.clip(y + 6, 0, 50) * 0.9))))
        out.append((far(c) * (0.86 + 0.3 * rough(x * 1.2, y * 1.2 + k))[:, None], ok & (y < -5.0 + 2.2 * rough(x * 0.7, k * 3.0) - k * 0.9)))
    return layer(out)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
PLAIN_ = plain_wall(pic, mask, 4, 70)
sheet = Sheet([(pic, mask)], 90, (PLAIN_,))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
C = shot.cell
# light falls through the leaves, in slow breaths
BEAM = lambda w, h: [("".join(("x" if (BAYER[j % 4, i % 4] + 0.47) < 0.62 * (1 - j / h) ** 0.7 * min(1, j / 26) * (1 - abs(i - j * 0.24 - w * 0.3) / (w * 0.22 + j * 0.05)) else ".") for i in range(w))) for j in range(h)]
for i, (x, w, a, t) in enumerate(((-62, 58, 0.20, 8), (6, 66, 0.26, 12), (62, 50, 0.16, 6))):
    layers.append(pixels(BEAM(w, 90), {"x": "#C8F0FF" if NIGHT else "#FFF8D8"}, 3.4, 0.43, shot.at, (x, -345), (0.5, 0), moves=[move("alpha", t, a * 0.35, a, a * 0.35, phase=i * 0.31)]))
# the edge of the blade gleams from the hilt down
for i in range(9):
    t = i / 8
    a, b = shot.spot(0.02 + math.sin(math.radians(5)) * (1.40 - 1.30 * t), 1.05 + math.cos(math.radians(5)) * (1.40 - 1.30 * t), 0.06)
    layers.append(pixels(["..x..", "..x..", "xxxxx", "..x..", "..x.."] if i in (0, 8) else [".x.", "xxx", ".x."], {"x": "#FFFFFF"}, C, 0.46, shot.at, (round(a, 1), round(b, 1)), moves=[move("alpha", 8, (0, 0), (0.10 + 0.030 * i, 0), (0.13 + 0.030 * i, 1), (0.20 + 0.030 * i, 0), (1, 0))]))
hx, hy = shot.spot(0.10, 2.0, 0.1)
layers += halo(shot.at, [(round(hx, 1), round(hy, 1), 90)], "#8AE8FF" if NIGHT else "#FFF0B0", 0.24, (0.5, 1, 0.5), 8, depth=0.29, levels=4)
MOTH = [["b..b", "bbbb", ".kk.", ".bb."], [".bb.", ".bb.", ".kk.", ".bb."]]
for i, (cx, cy, rx, ry, col) in enumerate(((-62, -96, 34, 22, "#8AD0FF"), (58, -118, 30, 26, "#FFD87A"), (-18, -46, 46, 14, "#F8B0D8"))):
    layers += frames(MOTH, {"b": col, "k": "#2A2030"}, C, 0.4, 0.6, shot.at, (cx, cy), moves=along(12, lambda t, i=i, rx=rx, ry=ry: (rx * math.cos(6.28319 * (t + i / 3)), ry * math.sin(6.28319 * 2 * (t + i / 3))), 24, turn=False))
for i in range(16):
    x, y = -165 + 330 * float(chance(i, 1.0)), -8 - 215 * float(chance(i, 2.0))
    layers.append(pixels(["x"] if i % 3 else [".x.", "xxx", ".x."], {"x": "#D8FFF0" if NIGHT else "#FFFFFF"}, C, 0.5 + 0.02 * (i % 6), shot.at, (round(x, 1), round(y, 1)), moves=[move("y", (8, 12)[i % 2], 5, -9, 5, phase=i * 0.618 % 1), move("x", 12, -6, 7, -6, phase=i * 0.37 % 1), move("alpha", (4, 6, 8)[i % 3], 0.1, 0.9, 0.1, phase=i * 0.29 % 1)], _glow="fire"))
write(__file__, layers + [shot.under("#16302A" if NIGHT else "#4E8A4A")], [PLAIN_, PLAIN_], [0, 1], L, still=1)
